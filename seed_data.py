import os
import django
import requests
from django.core.files.base import ContentFile

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'shoepalace.settings')
django.setup()

from app.models import Shoe, Brand, Category, ColorVariant, SizeStock


def download_image(url, filename):
    """Downloads an image from a URL and returns it as a Django ContentFile."""
    try:
        # Adding a User-Agent helps prevent the server from blocking the request
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        return ContentFile(response.content, name=filename)
    except Exception as e:
        print(f"⚠️ Failed to download image for {filename}: {e}")
        return None

def create_shoes():
    print("Setting up Brands and Categories...")

    nike, _ = Brand.objects.get_or_create(name="Nike")
    adidas, _ = Brand.objects.get_or_create(name="Adidas")
    new_balance, _ = Brand.objects.get_or_create(name="New Balance")

    sneakers, _ = Category.objects.get_or_create(name="Sneakers")
    running, _ = Category.objects.get_or_create(name="Running")

    # I have added real image URLs from Unsplash for each shoe!
    shoes_data = [
        {"brand": nike, "name": "Air Jordan 1 Retro High", "price": 15500, "cat": sneakers, "gender": "men",
         "color": "Chicago Red/White", "sku": "NK-AJ1-CHI",
         "img": "https://images.unsplash.com/photo-1552346154-21d32810aba3?w=600&q=80"},
        {"brand": adidas, "name": "Yeezy Boost 350 V2", "price": 22000, "cat": sneakers, "gender": "unisex",
         "color": "Zebra", "sku": "AD-YZY-ZBR",
         "img": "https://images.unsplash.com/photo-1584735175315-9d5df23860e6?w=600&q=80"},
        {"brand": new_balance, "name": "990v5", "price": 18500, "cat": running, "gender": "unisex", "color": "Grey",
         "sku": "NB-990-GRY", "img": "https://images.unsplash.com/photo-1539185441755-769473a23570?w=600&q=80"},
        {"brand": nike, "name": "Dunk Low", "price": 11000, "cat": sneakers, "gender": "women", "color": "Panda",
         "sku": "NK-DNK-PND", "img": "https://images.unsplash.com/photo-1595950653106-6c9ebd614d3a?w=600&q=80"},
        {"brand": adidas, "name": "Ultraboost 22", "price": 16000, "cat": running, "gender": "men",
         "color": "Core Black", "sku": "AD-UB22-BLK",
         "img": "https://images.unsplash.com/photo-1587563871167-1ee9c731aefb?w=600&q=80"},
        {"brand": nike, "name": "Air Force 1 '07", "price": 10500, "cat": sneakers, "gender": "kids",
         "color": "Triple White", "sku": "NK-AF1-WHT",
         "img": "https://images.unsplash.com/photo-1595341888016-a392ef81b7de?w=600&q=80"},
        {"brand": new_balance, "name": "550", "price": 12000, "cat": sneakers, "gender": "unisex",
         "color": "White Green", "sku": "NB-550-WHG",
         "img": "https://images.unsplash.com/photo-1608231387042-66d1773070a5?w=600&q=80"},
        {"brand": nike, "name": "Air Max 97", "price": 17500, "cat": sneakers, "gender": "men",
         "color": "Silver Bullet", "sku": "NK-AM97-SLV",
         "img": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80"},
        {"brand": adidas, "name": "Samba OG", "price": 9500, "cat": sneakers, "gender": "women", "color": "White Black",
         "sku": "AD-SMB-WHB", "img": "https://images.unsplash.com/photo-1514989940723-e8e51635b782?w=600&q=80"},
        {"brand": nike, "name": "ZoomX Vaporfly NEXT%", "price": 25000, "cat": running, "gender": "men",
         "color": "Volt", "sku": "NK-VFN-VLT",
         "img": "https://images.unsplash.com/photo-1606107557195-0e29a4b5b4aa?w=600&q=80"},
        {"brand": new_balance, "name": "2002R", "price": 14000, "cat": sneakers, "gender": "unisex",
         "color": "Protection Pack", "sku": "NB-2002R-PP",
         "img": "https://images.unsplash.com/photo-1560769629-975ec94e6a86?w=600&q=80"},
        {"brand": adidas, "name": "Forum Low", "price": 8500, "cat": sneakers, "gender": "kids", "color": "White Blue",
         "sku": "AD-FRM-WHB", "img": "https://images.unsplash.com/photo-1512374382149-233c42b6a83b?w=600&q=80"},
    ]

    print("Downloading images and adding products...")

    for data in shoes_data:
        shoe, shoe_created = Shoe.objects.get_or_create(
            name=data["name"],
            brand=data["brand"],
            defaults={
                "category": data["cat"],
                "gender": data["gender"],
                "description": f"A classic {data['brand'].name} silhouette. Perfect for everyday wear.",
                "base_price": data["price"],
                "is_active": True
            }
        )

        variant, variant_created = ColorVariant.objects.get_or_create(
            shoe=shoe,
            color=data["color"],
            sku=data["sku"],
            defaults={
                "price": data["price"],
                "is_active": True
            }
        )

        # Download and attach the image if it's a new variant
        if variant_created:
            filename = f"{data['sku']}.jpg"
            image_file = download_image(data["img"], filename)
            if image_file:
                variant.image.save(filename, image_file, save=True)

            # Add Sizes
            for size in ["40", "41", "42", "43", "44"]:
                SizeStock.objects.get_or_create(
                    variant=variant,
                    size_system="EU",
                    size=size,
                    defaults={"stock": 10}
                )
            print(f"✅ Added: {shoe.name} with image")
        else:
            print(f"⏭️ Skipped (already exists): {shoe.name}")


if __name__ == '__main__':
    create_shoes()