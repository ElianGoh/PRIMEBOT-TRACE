from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess,shutil
out=Path('art')
out.mkdir(exist_ok=True)
base='https://raw.githubusercontent.com/Arcane-WD/MajorProject/c0733d8ec8bf5d4e4d2f2c31a62ababa87a1cb7f/assets/furniture/kenney_furniture-kit/'
names='bookcaseOpen books chairDesk desk laptop radio plantSmall1 plantSmall2 plantSmall3 pottedPlant kitchenCabinet kitchenCabinetDrawer kitchenCabinetUpper kitchenCoffeeMachine kitchenFridge kitchenSink kitchenStove hoodModern toaster lampRoundFloor lampRoundTable loungeSofa loungeChair pillowBlue tableCoffee tableRound chairCushion sideTableDrawers bear cardboardBoxClosed'.split()
src=Path('cache/furniture/assets/furniture/kenney_furniture-kit')
shutil.copyfile(src/'License.txt',out/'License.txt')
for n in names:shutil.copyfile(src/'Models/GLTF format'/(n+'.glb'),out/(n+'.glb'))
shutil.copyfile('cache/studio.hdr',out/'studio.hdr')
