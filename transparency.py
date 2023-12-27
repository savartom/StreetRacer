from PIL import Image

img = Image.open('data/maps/green_forest/road.png')
img = img.convert("RGBA")
datas = img.getdata()

newData = []
for item in datas:
    if item[0] == 114 and item[1] == 152 and item[2] == 9:
        newData.append((0, 0, 0, 0))
    else:
        newData.append(item)

img.putdata(newData)
img.save("road.png", "PNG")
