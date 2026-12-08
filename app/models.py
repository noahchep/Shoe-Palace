from django.db import models
from django.core.validators import MinValueValidator
from django.utils.text import slugify


class TimeStampedModel(models.Model):
    """Abstract base — every row tracks creation/update. Useful for audit trails."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Brand(TimeStampedModel):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    logo = models.ImageField(upload_to="brands/", blank=True, null=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Category(TimeStampedModel):
    """e.g. Sneakers, Formal, Running, Boots. Supports nesting."""

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    parent = models.ForeignKey(
        "self", null=True, blank=True, related_name="children", on_delete=models.SET_NULL
    )
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Shoe(TimeStampedModel):
    """The parent product. Variants (colors/styles) carry images + SKUs."""

    class Gender(models.TextChoices):
        MEN = "men", "Men"
        WOMEN = "women", "Women"
        UNISEX = "unisex", "Unisex"
        KIDS = "kids", "Kids"

    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    brand = models.ForeignKey(Brand, related_name="shoes", on_delete=models.PROTECT)
    category = models.ForeignKey(Category, related_name="shoes", on_delete=models.PROTECT)
    gender = models.CharField(max_length=10, choices=Gender.choices, default=Gender.UNISEX)
    description = models.TextField(blank=True)

    base_price = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )

    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["gender"]),
            models.Index(fields=["is_active"]),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.brand.name} — {self.name}"


class ColorVariant(TimeStampedModel):
    """
    A specific colorway/style of a Shoe. Holds its own SKU, images, and price.
    Example: 'Air Max 90 — Black/Red' priced at 9,999 KES.
    """

    shoe = models.ForeignKey(Shoe, related_name="variants", on_delete=models.CASCADE)
    color = models.CharField(max_length=50)
    style = models.CharField(max_length=50, blank=True)  # e.g. "Low-top"
    sku = models.CharField(max_length=64, unique=True)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text="Actual selling price for this variant.",
    )
    image = models.ImageField(upload_to="shoes/", blank=True, null=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["shoe", "color"]
        constraints = [
            models.UniqueConstraint(
                fields=["shoe", "color", "style"], name="uniq_variant_per_shoe"
            )
        ]

    def __str__(self):
        label = self.color if not self.style else f"{self.color} — {self.style}"
        return f"{self.shoe.name} ({label})"


class SizeStock(TimeStampedModel):
    """
    Per-size stock for a ColorVariant.
    """

    class SizeSystem(models.TextChoices):
        EU = "EU", "EU"
        US = "US", "US"
        UK = "UK", "UK"

    variant = models.ForeignKey(ColorVariant, related_name="sizes", on_delete=models.CASCADE)
    size_system = models.CharField(
        max_length=2, choices=SizeSystem.choices, default=SizeSystem.EU
    )
    size = models.CharField(max_length=8)  # stored as string: "42", "9.5"
    stock = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["variant", "size_system", "size"]
        constraints = [
            models.UniqueConstraint(
                fields=["variant", "size_system", "size"], name="uniq_size_per_variant"
            )
        ]

    @property
    def in_stock(self) -> bool:
        return self.stock > 0

    def __str__(self):
        return f"{self.variant} — {self.size_system} {self.size} (stock={self.stock})"