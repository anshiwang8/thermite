#pragma once
#include "radar.h"

namespace thermite {
enum class Page : uint8_t { Live, Join, Stats, Choose, Dark };
enum class Key : uint8_t { Tick, A, B, HoldB };
struct Controls {
  Page page = Page::Live;
  Mode choice = Mode::Multi;
  Ms opened = 0;
  void show(Page next, Ms now) { page=next; opened=now; }
  // A command can leave this state machine only after hold, release, then
  // an explicit A click on a still-current confirmation page.
  Mode update(Key key, const Snapshot& data, Ms now) {
    if (page == Page::Choose && (now-opened >= 10000 || data.state(now)!=Link::Data)) {
      show(Page::Live,now);
      return Mode::Unknown;
    }
    if (now-opened >= (page==Page::Join?30000:45000)) page=Page::Dark;
    if (key==Key::Tick) return Mode::Unknown;
    if (page==Page::Choose) {
      if (key==Key::A) { show(Page::Stats,now); return choice; }
      if (key==Key::B) choice=choice==Mode::Multi?Mode::Single:Mode::Multi;
      if (key==Key::HoldB) show(Page::Live,now);
    } else if (key==Key::HoldB) {
      if (data.state(now)==Link::Data && page!=Page::Dark && page!=Page::Join) {
        choice=data.mode==Mode::Multi?Mode::Single:Mode::Multi;
        show(Page::Choose,now);
      } else show(Page::Stats,now);
    } else if (key==Key::A) show(page==Page::Join?Page::Live:Page::Join,now);
    else if (key==Key::B) show(page==Page::Live?Page::Stats:Page::Live,now);
    return Mode::Unknown;
  }
};
} // namespace thermite
