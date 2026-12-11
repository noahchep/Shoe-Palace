from django.db import models
from django.contrib.auth.models import User  # Added import


class Order(models.Model):
    STATUS = [('pending', 'Pending'), ('paid', 'Paid'), ('failed', 'Failed')]

    # Added ForeignKey to link the order to the logged-in user
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=12)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=10, choices=STATUS, default='pending')
    mpesa_checkout_id = models.CharField(max_length=100, blank=True)
    mpesa_receipt = models.CharField(max_length=50, blank=True)
    result_desc = models.CharField(max_length=255, blank=True)
    created = models.DateTimeField(auto_now_add=True)

    delivery_location = models.CharField(max_length=255, blank=True,
                                         help_text="Town, Estate, or specific delivery instructions")

    # ⚠️ LOCATION_CHOICES must be inside the Order class
    LOCATION_CHOICES = [
        # --- Nairobi ---
        ('abc_place', 'ABC Place (Total Petrol Station) - KES 1'),
        ('airport_jkia', 'Airport JKIA (Outside Cargo Centre) - KES 1'),
        ('athi_river', 'Athi River (Chaster Arcade) - KES 2'),
        ('buruburu', 'Buruburu (Shopping Centre) - KES 1'),
        ('kampus_mall', 'Kampus Mall (University Way) - KES 1'),
        ('afya_centre', 'Afya Centre (Oil Libya) - KES 1'),
        ('moi_avenue', 'Moi Avenue (Next to Equity) - KES 1'),
        ('koinange', 'Koinange Street (Opposite Chai House) - KES 1'),
        ('standard_street', 'Standard Street (Opposite NCBA) - KES 1'),
        ('hilton_arcade', 'Hilton Arcade (Office 1 & 2) - KES 1'),
        ('community_area', 'Community Area (Opp. Public Works) - KES 1'),
        ('karen', 'Karen (Shell Petrol Station) - KES 2'),
        ('dagoretti', 'Dagoretti (Total Petrol Station) - KES 1'),
        ('hurlingham', 'Hurlingham (Kenol Petrol Station) - KES 1'),
        ('industrial_area', 'Industrial Area (Enterprise Rd) - KES 1'),
        ('kiambu', 'Kiambu (Diana House) - KES 2'),
        ('kirinyaga_road', 'Kirinyaga Road (Opposite Shell) - KES 1'),
        ('kitengela', 'Kitengela (Kenol Kobil) - KES 2'),
        ('limuru_road', 'Limuru Road (Total Petrol Station) - KES 2'),
        ('embakasi_hub', 'Embakasi Hub (Opposite Taj Mall) - KES 1'),
        ('city_branch', 'City Branch (Mawa Court) - KES 1'),
        ('ngong', 'Ngong (Opposite Naivas) - KES 2'),
        ('riverside', 'Riverside (German Embassy) - KES 1'),
        ('rongai', 'Rongai (Kobil Petrol Station) - KES 2'),
        ('un_gigiri', 'UN-Gigiri (Kobil Petrol Station) - KES 1'),
        ('westlands', 'Westlands (Shell Petrol Station) - KES 1'),
        ('wilson_airport', 'Wilson Airport (Opposite Shell) - KES 1'),
        ('witu_road', 'Witu Road (Next to Toyota) - KES 1'),
        ('survey_thika', 'Survey (Shell, Thika Road) - KES 2'),
        ('thome', 'Thome (Shell, Thika Road) - KES 2'),

        # --- Western / Nyanza ---
        ('kisumu', 'Kisumu (Lumino Road) - KES 3'),
        ('kakamega', 'Kakamega Town - KES 3'),
        ('homa_bay', 'Homa Bay (Sanyocco Plaza) - KES 3'),
        ('mbita', 'Mbita (Opposite Police Station) - KES 4'),
        ('busia', 'Busia (Kampala Street) - KES 3'),
        ('mumias', 'Mumias (Lumino Road) - KES 3'),
        ('webuye', 'Webuye (Moi Avenue) - KES 4'),
        ('bondo', 'Bondo (Bondo–Usenge Road) - KES 4'),
        ('luanda', 'Luanda (Kisumu–Busia Road) - KES 4'),
        ('awendo', 'Awendo (NKB Building) - KES 4'),
        ('kisii', 'Kisii Town - KES 3'),
        ('keroka', 'Keroka (Kisii–Nairobi Hwy) - KES 4'),
        ('sotik', 'Sotik (Nyati House) - KES 4'),
        ('nyamira', 'Nyamira (Next to Family Bank) - KES 4'),
        ('bomet', 'Bomet (KFA Building) - KES 3'),
        ('njabini', 'Njabini (Opposite Tulanga) - KES 4'),
        ('maua', 'Maua (Robins Building) - KES 4'),

        # --- Rift Valley ---
        ('nakuru_cbd', 'Nakuru CBD (Opposite IEBC) - KES 2'),
        ('nakuru_nyerere', 'Nakuru Nyerere (Next to Nakumatt) - KES 2'),
        ('naivasha', 'Naivasha (Viewers Park) - KES 2'),
        ('gilgil', 'Gilgil (Chania Plaza) - KES 2'),
        ('eldoret', 'Eldoret Town - KES 3'),
        ('kabarnet', 'Kabarnet (Stadium View) - KES 4'),
        ('eldama_ravine', 'Eldama Ravine (Eldoret Rd) - KES 4'),
        ('kericho', 'Kericho (Molo–Kericho Rd) - KES 3'),
        ('kapsabet', 'Kapsabet (Lessos Building) - KES 3'),
        ('loitoktok', 'Loitoktok (Ledada House) - KES 4'),
        ('kitale', 'Kitale (Lulu House) - KES 3'),
        ('kapenguria', 'Kapenguria (Makutano) - KES 4'),
        ('kilgoris', 'Kilgoris (Next to Equity) - KES 4'),

        # --- Central / Eastern ---
        ('thika', 'Thika (Wande House) - KES 2'),
        ('ruiru', 'Ruiru (Oil Libya) - KES 2'),
        ('nyeri', 'Nyeri (Kona Building) - KES 2'),
        ('muranga', 'Murang\'a (Ngeka Centre) - KES 2'),
        ('limuru', 'Limuru (Opposite Manga Hotel) - KES 2'),
        ('nanyuki', 'Nanyuki (Kioo Building) - KES 3'),
        ('nyahururu', 'Nyahururu (Kenyatta Ave) - KES 2'),
        ('kerugoya', 'Kerugoya (Bingwa SACCO) - KES 3'),
        ('embu', 'Embu (Kinmjoy Building) - KES 3'),
        ('mwea', 'Mwea (Next to Co-op) - KES 3'),
        ('meru', 'Meru Town - KES 3'),
        ('karatina', 'Karatina (Mwai Building) - KES 3'),

        # --- Coast / South Eastern ---
        ('mombasa_cbd', 'Mombasa CBD (Cinemax) - KES 3'),
        ('mombasa_likoni', 'Mombasa Likoni (Total) - KES 3'),
        ('mombasa_nkuruma', 'Mombasa Nkuruma Rd (NSSF) - KES 3'),
        ('mtwapa', 'Mtwapa (Mtwapa Mall) - KES 3'),
        ('diani', 'Diani (Barclays Shopping Centre) - KES 4'),
        ('malindi', 'Malindi (Lamu Road) - KES 3'),
        ('kilifi', 'Kilifi (Malindi Road) - KES 3'),
        ('watamu', 'Watamu (Karmas Building) - KES 4'),
        ('voi', 'Voi (Maghonyi Plaza) - KES 3'),
        ('garissa', 'Garissa (Maendeleo Plaza) - KES 4'),

        # --- Eastern / North Eastern ---
        ('machakos', 'Machakos (Kinyali Building) - KES 2'),
        ('kitui', 'Kitui Town - KES 3'),
        ('kibwezi', 'Kibwezi (Market Street) - KES 3'),
        ('isiolo', 'Isiolo (Moti Pearl Hotel) - KES 4'),
        ('malaba', 'Malaba (Tasia Building) - KES 4'),

        # --- Western (additional) ---
        ('bungoma', 'Bungoma Town - KES 3'),
        ('migori', 'Migori (Nyasare Road) - KES 4'),

        # --- Door Delivery ---
        ('delivery', 'Home Delivery (Enter Address) - KES 5'),
    ]

    delivery_location = models.CharField(max_length=50, choices=LOCATION_CHOICES, default='abc_place')
    delivery_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    delivery_address = models.TextField(blank=True, help_text="Required if Home Delivery is selected")

    def __str__(self):
        return f"Order #{self.id} - {self.full_name} ({self.status})"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    size_stock_id = models.PositiveIntegerField()
    name = models.CharField(max_length=200)
    color = models.CharField(max_length=50, blank=True)
    size = models.CharField(max_length=20)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField()