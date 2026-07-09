import qrcode

url = "https://library-management-system-5190.onrender.com"

img = qrcode.make(url)
img.save("library_qr.png")

print("QR Code Created Successfully!")