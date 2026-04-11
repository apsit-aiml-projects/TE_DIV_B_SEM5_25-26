import pytesseract

# Print Tesseract version
print("Tesseract Version:", pytesseract.get_tesseract_version())

# Print Tesseract executable path
print("Tesseract Path:", pytesseract.pytesseract.tesseract_cmd)

# Print installed languages
print("Installed Languages:", pytesseract.get_languages(config=''))
