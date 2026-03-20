from PIL import Image

def _get_binary_from_string(text: str) -> str:
    """Converts a string to a binary sequence."""
    return ''.join(format(ord(char), "08b") for char in text)

def embed_message_lsb(image_path: str, message: str, output_path: str) -> str:
    """
    Embeds a message into an image using LSB steganography.
    Uses an end delimiter `||END||` to signal extraction completion.
    """
    img = Image.open(image_path).convert("RGBA")
    pixels = img.load()
    width, height = img.size

    # Append the delimiter to the message
    message += "||END||"
    binary_message = _get_binary_from_string(message)
    message_length = len(binary_message)

    if message_length > width * height * 3:
        raise ValueError(
            "Message is too large to compress in this image. "
            "Maximum capacity: {} bits, Required: {} bits.".format(
                width * height * 3, message_length
            )
        )

    idx = 0
    # Iterate through the image pixels
    for y in range(height):
        for x in range(width):
            if idx >= message_length:
                break
            
            r, g, b, a = pixels[x, y]
            
            # Embed bits into R, G, B channels
            if idx < message_length:
                r = (r & ~1) | int(binary_message[idx])
                idx += 1
            if idx < message_length:
                g = (g & ~1) | int(binary_message[idx])
                idx += 1
            if idx < message_length:
                b = (b & ~1) | int(binary_message[idx])
                idx += 1

            pixels[x, y] = (r, g, b, a)
        
        if idx >= message_length:
            break

    # We must save as PNG to prevent lossy compression ruining LSB
    img.save(output_path, "PNG")
    return output_path

def extract_message_lsb(image_path: str) -> str:
    """
    Extracts an embedded LSB string from an image using the `||END||` delimiter.
    """
    img = Image.open(image_path).convert("RGBA")
    pixels = img.load()
    width, height = img.size

    binary_data = ""
    # Extract bits from the R, G, B channels
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            binary_data += str(r & 1)
            binary_data += str(g & 1)
            binary_data += str(b & 1)

    # Convert binary sequence to string
    all_bytes = [binary_data[i: i+8] for i in range(0, len(binary_data), 8)]
    
    decoded_data = ""
    for byte in all_bytes:
        if len(byte) < 8:
            break
        char = chr(int(byte, 2))
        decoded_data += char
        
        if decoded_data.endswith("||END||"):
            return decoded_data[:-7] # return without the delimiter

    raise ValueError("End delimiter not found. No stego message embedded or image corrupted.")
