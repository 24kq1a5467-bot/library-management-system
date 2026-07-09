import qrcode

# Your Flask application URL
url =  "http://10.94.213.91:5000"


# Create QR Code
img = qrcode.make(url)

# Save QR Code image
img.save("library_qr.png")

print("===================================")
print("✅ QR Code Created Successfully!")
print("Saved as: library_qr.png")
print("URL:", url)
print("===================================")