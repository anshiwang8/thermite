// Thermite V5. Portable decoder + explicitly requested mode change.
// Ai-Thinker Rd-03D_V2 Quick Start v1.0.0, sections 3.1, 3.2, 3.5, 3.6.
// No allocation. Feed a single monotonic millisecond clock to all methods.
#pragma once
#include <stdint.h>
#include <stdio.h>
#include <string.h>

namespace thermite {
using Ms = uint64_t;
static const uint32_t FRESH_MS = 1000;
static const uint32_t ACK_MS = 750;
static const uint32_t GAP_MS = 60;
static const uint32_t MAX_RANGE_MM = 8000; // display filter, not a detection guarantee

struct Point {
  uint8_t slot;
  int16_t x, y, speed; // mm, mm, cm/s
  uint16_t cell;       // resolution reported by module, mm
};
enum class Link : uint8_t { Wait, Data, Stale, Framing, Range, Serial, Config, Restart };
enum class Mode : uint8_t { Unknown, Single, Multi };
enum class Command : uint8_t { None, Busy, Applied, Rejected, Timeout, Serial };
inline const char* label(Link k) {
  switch (k) {
    case Link::Data: return "live";
    case Link::Stale: return "stale";
    case Link::Framing: return "framing";
    case Link::Range: return "range";
    case Link::Serial: return "uart";
    case Link::Config: return "changing";
    case Link::Restart: return "resuming";
    default: return "waiting";
  }
}
inline const char* label(Mode k) {
  return k == Mode::Multi ? "multi" : (k == Mode::Single ? "single" : "unknown");
}
inline const char* label(Command k) {
  switch (k) {
    case Command::Busy: return "pending";
    case Command::Applied: return "ack";
    case Command::Rejected: return "nack";
    case Command::Timeout: return "timeout";
    case Command::Serial: return "uart";
    default: return "none";
  }
}
struct Snapshot {
  Point p[3];
  Ms at;
  uint32_t seq, bad, rejected, errors;
  uint8_t count;
  bool seen;
  Link link;
  Mode mode;
  Command result;
  uint32_t age(Ms now) const {
    if (!seen || now < at || now - at > UINT32_MAX) return UINT32_MAX;
    return uint32_t(now - at);
  }
  Link state(Ms now) const {
    return link == Link::Data && age(now) >= FRESH_MS ? Link::Stale : link;
  }
};
inline uint16_t le(const uint8_t *v) {
  return uint16_t(v[0]) | (uint16_t(v[1]) << 8);
}
inline int16_t signedWord(const uint8_t *v) {
  int bits = le(v);
  return (bits & 0x8000) ? int16_t(bits & 0x7fff) : int16_t(-bits);
}

class Radar {
  Snapshot s{};
  uint8_t buf[42]{};
  uint8_t n = 0;
  Ms lastByte = 0, sentAt = 0;
  uint8_t step = 0;
  Mode want = Mode::Unknown;
  Command outcome = Command::None;
  bool waiting = false;

  void clear(Link reason) {
    s.count = 0;
    memset(s.p, 0, sizeof(s.p));
    s.link = reason;
  }
  void malformed() {
    ++s.bad;
    if (!step) clear(Link::Framing);
  }
  void finish(Ms now) {
    step = 0;
    waiting = false;
    s.result = outcome;
    s.mode = outcome == Command::Applied ? want : Mode::Unknown;
    clear(Link::Restart);
    sentAt = now;
  }
  void advance(Command c, Ms now) {
    waiting = false;
    if (c != Command::Applied && outcome == Command::Applied) outcome = c;
    if (step == 0xfe) { finish(now); return; }
    // Attempt to leave configuration even on an unsuccessful enter/select.
    step = step == 0xff && c == Command::Applied
         ? (want == Mode::Multi ? 0x90 : 0x80) : 0xfe;
  }
  void ack(Ms now) {
    if (!waiting || buf[6] != step || buf[7] != 1) return;
    const uint16_t status = le(buf + 8);
    // Successful enter ACK must include protocol version and buffer length.
    if (!status && buf[4] != (step == 0xff ? 8 : 4)) { malformed(); return; }
    advance(status ? Command::Rejected : Command::Applied, now);
  }
  void report(Ms now) {
    if (step) return;
    Point parsed[3]{};
    uint8_t count = 0;
    for (uint8_t i=0; i<3; ++i) {
      const uint8_t *a = buf + 4 + 8*i;
      if (!(le(a) | le(a+2) | le(a+4) | le(a+6))) continue;
      Point p{uint8_t(i+1), signedWord(a), signedWord(a+2), signedWord(a+4), le(a+6)};
      // Reject the entire report on an unsupported point. A partial set
      // or a fresh zero here could be mistaken for a measured empty result.
      uint32_t d2 = uint32_t(int32_t(p.x)*p.x) + uint32_t(int32_t(p.y)*p.y);
      if (p.y < 0 || !d2 || !p.cell || d2 > MAX_RANGE_MM * MAX_RANGE_MM) {
        ++s.rejected;
        clear(Link::Range);
        return;
      }
      parsed[count++] = p;
    }
    memcpy(s.p, parsed, sizeof(parsed));
    s.count = count;
    s.seen = true;
    s.at = now;
    ++s.seq;
    s.link = Link::Data;
  }
  void skip() {
    --n;
    if (n) memmove(buf,buf+1,n);
  }
  void parse(Ms now) {
    static const uint8_t header[] = {0xaa,0xff,3,0};
    static const uint8_t response[] = {0xfd,0xfc,0xfb,0xfa};
    static const uint8_t end[] = {4,3,2,1};
    while (n) {
      const uint8_t k = n < 4 ? n : 4;
      bool data = !memcmp(buf,header,k);
      if (!data && memcmp(buf,response,k)) { skip(); continue; }
      if (n < 6) return;
      uint16_t len = data ? 20 : le(buf+4);
      if (!data && (len < 4 || len > 32)) { malformed(); skip(); continue; }
      if (n < len+10) return;
      bool good = data ? (buf[28] == 0x55 && buf[29] == 0xcc)
                       : !memcmp(buf+6+len,end,4);
      if (!good) { malformed(); skip(); continue; }
      if (data) report(now); else ack(now);
      const uint8_t used = uint8_t(len + 10);
      n -= used;
      if (n) memmove(buf,buf+used,n);
    }
  }
public:
  const Snapshot& snapshot() const { return s; }
  bool busy() const { return step != 0; }
  bool request(Mode mode, Ms now) {
    if (step || (mode != Mode::Single && mode != Mode::Multi)
        || s.state(now) != Link::Data) return false;
    clear(Link::Config);
    s.result = Command::Busy;
    outcome = Command::Applied;
    want = mode;
    step = 0xff;
    waiting = false;
    n = 0;
    return true;
  }
  // Call from the UART owner. A nonzero result must be written once.
  size_t transmit(uint8_t (&b)[14], Ms now) {
    if (!step || waiting) return 0;
    const uint8_t cmd[] = {0xfd,0xfc,0xfb,0xfa,2,0,step,0,4,3,2,1};
    memcpy(b,cmd,sizeof(cmd));
    if (step == 0xff) {
      b[4] = 4;
      b[8] = 1; b[9] = 0;
      memcpy(b+10,cmd+8,4);
    }
    waiting = true;
    sentAt = now;
    return step == 0xff ? 14 : 12;
  }
  void serialFault(Ms now) {
    n = 0;
    ++s.errors;
    if (step) advance(Command::Serial,now);
    else clear(Link::Serial);
  }
  void tick(Ms now) {
    if (n && now-lastByte >= GAP_MS) {
      if (n >= 4) malformed();
      n = 0;
    }
    if (waiting && now-sentAt >= ACK_MS) advance(Command::Timeout,now);
    if (s.link == Link::Restart && now-sentAt >= FRESH_MS) clear(Link::Stale);
    if (s.state(now) == Link::Stale && s.link == Link::Data) clear(Link::Stale);
  }
  void feed(uint8_t v, Ms now) {
    tick(now);
    lastByte = now;
    if (n >= sizeof(buf)) { malformed(); n = 0; }
    buf[n++] = v;
    parse(now);
  }
};

// V4-compatible target tuple. Cells and command diagnostics are additive.
// No coordinates survive a stale/fault snapshot, even if the receiver stalls.
inline size_t serialize(const Snapshot& s, Ms now, int mv, char* out, size_t cap) {
  if (!cap || out == nullptr || s.count > 3) return 0;
  const Link k = s.state(now);
  const bool ok = k == Link::Data;
  int n = snprintf(out,cap,
    "{\"ok\":%s,\"age\":%lu,\"mv\":%d,\"seq\":%lu,\"frame\":%lu,\"status\":\"%s\","
    "\"mode\":\"%s\",\"cmd\":\"%s\",\"bad\":%lu,\"rejected\":%lu,"
    "\"errors\":%lu,\"ttl\":%lu,\"targets\":[",
    ok?"true":"false",(unsigned long)s.age(now),mv,(unsigned long)s.seq,(unsigned long)s.seq,
    label(k),label(s.mode),label(s.result),(unsigned long)s.bad,
    (unsigned long)s.rejected,(unsigned long)s.errors,(unsigned long)FRESH_MS);
  if (n < 0 || size_t(n) >= cap) return 0;
  const uint8_t count = ok ? s.count : 0;
  for (uint8_t i=0;i<count;++i) {
    const Point& p = s.p[i];
    int m = snprintf(out+n,cap-n,"%s[%u,%d,%d,%d]",i?",":"",unsigned(p.slot),
        int(p.x),int(p.y),int(p.speed));
    if (m < 0 || size_t(m) >= cap-size_t(n)) return 0;
    n += m;
  }
  int m = snprintf(out+n,cap-n,"],\"cell\":[");
  if (m < 0 || size_t(m) >= cap-size_t(n)) return 0;
  n += m;
  for (uint8_t i=0;i<count;++i) {
    m=snprintf(out+n,cap-n,"%s%u",i?",":"",unsigned(s.p[i].cell));
    if (m < 0 || size_t(m) >= cap-size_t(n)) return 0;
    n += m;
  }
  if (cap - size_t(n) < 3) return 0;
  memcpy(out+n,"]}",3);
  return size_t(n)+2;
}
} // namespace thermite
