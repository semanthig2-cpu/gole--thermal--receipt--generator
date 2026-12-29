from PIL import Image
def pixels_to_mm(pixels,dpi=203):
    if dpi<=0: raise ValueError("dpi must be positive")
    return pixels/dpi*25.4
def measure_image(path,dpi=203):
    with Image.open(path) as im: w,h=im.size
    return {"width_px":w,"height_px":h,"length_mm":pixels_to_mm(h,dpi)}
