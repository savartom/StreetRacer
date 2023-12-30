from PIL import Image

img = Image.open('data/maps/green_forest/road.png')
img = img.convert("RGBA")
datas = img.getdata()

newData = []
for item in datas:
    if item[0] == 86 and item[1] == 135 and item[2] == 8:
        newData.append((86, 135, 8, 255))
    else:
        newData.append(item)

img.putdata(newData)
img.save("road.png", "PNG")
