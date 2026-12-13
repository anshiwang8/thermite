import fs from 'node:fs'
const note=`Thermite V5 room simulator
--------------------------
The CAD, firmware decoder, frozen model and scoring routines come from the Thermite workspace.

The X4M200 signal plots and derived scores use the dataset "Machine Learning-based Human Life Detection Behind Walls Exploiting a UWB Radar Sensor" by Dimitris Uzunidis, Panagiotis Kasnesis, Charalampos Z. Patrikakis and Stelios A. Mitilineos, University of West Attica, 2024, Zenodo, version 1.0, https://doi.org/10.5281/zenodo.10779256 . No raw recording files are bundled. The multi-person scenes are constructed examples.

Installer adapted from Innerscene, Maya, Locomotion collection, based on MakeHuman / MPFB, CC0.
https://www.innerscene.com/tools/library/3d-parts/locomotion-collection-maya-3d-person-animated-1499b2fd
Occupants adapted from Miami Streetlife, Six Shared-Rig Pedestrians, CC0.
https://willitblender.dev/assets/fe040fa0-eed7-4cd5-b00c-8be59e5c09a0
Wood Floor and Painted Plaster Wall textures from Poly Haven, CC0.
https://polyhaven.com/a/wood_floor
https://polyhaven.com/a/painted_plaster_wall
https://creativecommons.org/publicdomain/zero/1.0/

The simulator uses the following libraries, icons and typefaces.
`
const pkg=['three','n8ao','postprocessing','lucide','@fontsource-variable/manrope','@fontsource/ibm-plex-mono']
const notices=pkg.map(n=>{
 const dir='node_modules/'+n+'/'
 const data=JSON.parse(fs.readFileSync(dir+'package.json','utf-8'))
 return '\n'+n+' '+data.version+'\n\n'+fs.readFileSync(dir+(n==='postprocessing'?'LICENSE.md':'LICENSE'),'utf-8')+'\n'
}).join('')
fs.writeFileSync('../../outputs/Thermite-Studio/Credits.txt',note+notices)
export default note+notices;
