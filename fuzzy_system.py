def triangular_membership(x, a, b, c):
    """x değerinin (a, b, c) üçgenindeki üyelik derecesini hesaplar."""

    if not a < b < c:
        raise ValueError("Üçgen noktaları a < b < c olmalıdır.")

    # Üçgenin dışında veya tabanın uçlarındaysa üyelik sıfırdır.
    if x <= a or x >= c:
        return 0.0

    # Tepe noktasında üyelik tamdır.
    if x == b:
        return 1.0

    # Üçgenin yükselen kenarı.
    if x < b:
        return (x - a) / (b - a)

    # Üçgenin azalan kenarı.
    return (c - x) / (c - b)
def trapezoidal_membership(x, a, b, c, d):
    """x değerinin (a, b, c, d) yamuğundaki üyeliğini hesaplar."""

    if not (a <= b <= c <= d) or a == d:
        raise ValueError(
            "Noktalar a <= b <= c <= d olmalı ve a < d olmalıdır."
        )

    # Tanımlı aralığın dışında üyelik sıfırdır.
    if x < a or x > d:
        return 0.0

    # Düz tepe bölgesi, uçlarda dik kenar olan durumları da kapsar.
    if b <= x <= c:
        return 1.0

    # Yükselen kenar.
    if x < b:
        return (x - a) / (b - a)

    # Azalan kenar.
    return (d - x) / (d - c)
def fuzzify_income(income):
    """Gelirin bütün kategorilere üyeliklerini hesaplar."""

    return {
        "Low": trapezoidal_membership(
            income, 0, 0, 10000, 25000
        ),
        "Medium": triangular_membership(
            income, 15000, 35000, 55000
        ),
        "High": triangular_membership(
            income, 40000, 60000, 80000
        ),
        "Very_high": trapezoidal_membership(
            income, 60000, 80000, 100000, 100000
        ),
    }


def fuzzify_assets(assets):
    """Varlıkların bütün kategorilere üyeliklerini hesaplar."""

    return {
        "Low": trapezoidal_membership(
            assets, 0, 0, 0, 150000
        ),
        "Medium": trapezoidal_membership(
            assets, 50000, 250000, 450000, 650000
        ),
        "High": trapezoidal_membership(
            assets, 500000, 700000, 1000000, 1000000
        ),
    }


def applicant_membership(score, category):
    """Başvuran çıktı kümesinin belirtilen puandaki üyeliği."""

    if category == "Low":
        return trapezoidal_membership(
            score, 0, 0, 2, 4
        )

    if category == "Medium":
        return triangular_membership(
            score, 2, 5, 8
        )

    if category == "High":
        return trapezoidal_membership(
            score, 6, 8, 10, 10
        )

    raise ValueError(f"Bilinmeyen başvuran kategorisi: {category}")
  
APPLICANT_RULES = [
    ("Low", "Low", "Low"),
    ("Low", "Medium", "Low"),
    ("Low", "High", "Medium"),
    ("Low", "Very_high", "High"),

    ("Medium", "Low", "Low"),
    ("Medium", "Medium", "Medium"),
    ("Medium", "High", "High"),
    ("Medium", "Very_high", "High"),

    ("High", "Low", "Medium"),
    ("High", "Medium", "Medium"),
    ("High", "High", "High"),
    ("High", "Very_high", "High"),
] 
HOUSE_RULES = [
    ("Low", None, "Low"),
    (None, "Bad", "Low"),

    ("Low", "Bad", "Very_low"),
    ("Medium", "Bad", "Low"),
    ("High", "Bad", "Medium"),
    ("Very_high", "Bad", "High"),

    ("Low", "Fair", "Low"),
    ("Medium", "Fair", "Medium"),
    ("High", "Fair", "High"),
    ("Very_high", "Fair", "Very_high"),

    ("Low", "Excellent", "Medium"),
    ("Medium", "Excellent", "High"),
    ("High", "Excellent", "Very_high"),
    ("Very_high", "Excellent", "Very_high"),
]
CREDIT_RULES = [
    ([("Income", "Low"), ("Interest", "Medium")], "Very_low"),
    ([("Income", "Low"), ("Interest", "High")], "Very_low"),
    ([("Income", "Medium"), ("Interest", "High")], "Low"),

    ([("Applicant", "Low")], "Very_low"),
    ([("House", "Very_low")], "Very_low"),

    ([("Applicant", "Medium"), ("House", "Very_low")], "Low"),
    ([("Applicant", "Medium"), ("House", "Low")], "Low"),
    ([("Applicant", "Medium"), ("House", "Medium")], "Medium"),
    ([("Applicant", "Medium"), ("House", "High")], "High"),
    ([("Applicant", "Medium"), ("House", "Very_high")], "High"),

    ([("Applicant", "High"), ("House", "Very_low")], "Low"),
    ([("Applicant", "High"), ("House", "Low")], "Medium"),
    ([("Applicant", "High"), ("House", "Medium")], "High"),
    ([("Applicant", "High"), ("House", "High")], "High"),
    ([("Applicant", "High"), ("House", "Very_high")], "Very_high"),
]

def evaluate_applicant(income, assets):
    """Mamdani yöntemiyle 0–10 arasında başvuran puanı hesaplar."""

    if not 0 <= income <= 100000:
        raise ValueError("Gelir 0–100000 dolar arasında olmalıdır.")

    if not 0 <= assets <= 1000000:
        raise ValueError("Varlıklar 0–1000000 dolar arasında olmalıdır.")

    income_memberships = fuzzify_income(income)
    asset_memberships = fuzzify_assets(assets)

    # Her çıktı kategorisinin toplam etkinleşme yüksekliği.
    output_strengths = {
        "Low": 0.0,
        "Medium": 0.0,
        "High": 0.0,
    }

    active_rules = []

    for rule_number, rule in enumerate(APPLICANT_RULES, start=1):
        asset_category, income_category, output_category = rule

        strength = min(
            asset_memberships[asset_category],
            income_memberships[income_category],
        )

        output_strengths[output_category] = max(
            output_strengths[output_category],
            strength,
        )

        if strength > 0:
            active_rules.append((rule_number, strength))

    # 0–10 aralığını 1000 küçük parçaya ayır.
    sample_count = 1000
    step = 10 / sample_count

    weighted_sum = 0.0
    membership_sum = 0.0

    for i in range(sample_count):
        # Her küçük parçanın orta noktasını kullan.
        score = (i + 0.5) * step
        combined_membership = 0.0

        for category, strength in output_strengths.items():
            original_membership = applicant_membership(
                score, category
            )

            clipped_membership = min(
                strength, original_membership
            )

            combined_membership = max(
                combined_membership, clipped_membership
            )

        weighted_sum += score * combined_membership
        membership_sum += combined_membership

    if membership_sum == 0:
        raise ValueError("Hiçbir kural çıktı üretmedi.")

    applicant_score = weighted_sum / membership_sum

    return applicant_score, output_strengths, active_rules
def fuzzify_market_value(market_value):
    """Evin piyasa değerinin kategori üyeliklerini hesaplar."""

    return {
        "Low": trapezoidal_membership(
            market_value, 0, 0, 75000, 100000
        ),
        "Medium": trapezoidal_membership(
            market_value, 50000, 100000, 200000, 250000
        ),
        "High": trapezoidal_membership(
            market_value, 200000, 300000, 650000, 850000
        ),
        "Very_high": trapezoidal_membership(
            market_value, 650000, 850000, 1000000, 1000000
        ),
    }

def fuzzify_location(location):
    """Konum puanının kategori üyeliklerini hesaplar."""

    return {
        "Bad": trapezoidal_membership(
            location, 0, 0, 1.5, 4
        ),
        "Fair": trapezoidal_membership(
            location, 2.5, 5, 6, 8.5
        ),
        "Excellent": trapezoidal_membership(
            location, 6, 8.5, 10, 10
        ),
    }
def house_membership(score, category):
    """Ev çıktı kümesinin belirtilen puandaki üyeliğini hesaplar."""

    if category == "Very_low":
        return trapezoidal_membership(
            score, 0, 0, 0, 3
        )

    if category == "Low":
        return triangular_membership(
            score, 0, 3, 6
        )

    if category == "Medium":
        return triangular_membership(
            score, 2, 5, 8
        )

    if category == "High":
        return triangular_membership(
            score, 4, 7, 10
        )

    if category == "Very_high":
        return trapezoidal_membership(
            score, 7, 10, 10, 10
        )

    raise ValueError(f"Bilinmeyen ev kategorisi: {category}")
def evaluate_house(market_value, location):
    """Mamdani yöntemiyle 0–10 arasında ev puanı hesaplar."""

    if not 0 <= market_value <= 1000000:
        raise ValueError(
            "Piyasa değeri 0–1000000 dolar arasında olmalıdır."
        )

    if not 0 <= location <= 10:
        raise ValueError("Konum puanı 0–10 arasında olmalıdır.")

    market_memberships = fuzzify_market_value(market_value)
    location_memberships = fuzzify_location(location)

    output_strengths = {
        "Very_low": 0.0,
        "Low": 0.0,
        "Medium": 0.0,
        "High": 0.0,
        "Very_high": 0.0,
    }

    active_rules = []

    for rule_number, rule in enumerate(HOUSE_RULES, start=1):
        market_category, location_category, output_category = rule

        condition_degrees = []

        if market_category is not None:
            condition_degrees.append(
                market_memberships[market_category]
            )

        if location_category is not None:
            condition_degrees.append(
                location_memberships[location_category]
            )

        strength = min(condition_degrees)

        output_strengths[output_category] = max(
            output_strengths[output_category],
            strength,
        )

        if strength > 0:
            active_rules.append((rule_number, strength))

    # Birleşik çıktı grafiğinin ağırlık merkezini hesapla.
    sample_count = 1000
    step = 10 / sample_count

    weighted_sum = 0.0
    membership_sum = 0.0

    for i in range(sample_count):
        score = (i + 0.5) * step
        combined_membership = 0.0

        for category, strength in output_strengths.items():
            original_membership = house_membership(
                score, category
            )

            clipped_membership = min(
                strength, original_membership
            )

            combined_membership = max(
                combined_membership, clipped_membership
            )

        weighted_sum += score * combined_membership
        membership_sum += combined_membership

    if membership_sum == 0:
        raise ValueError("Hiçbir ev kuralı çıktı üretmedi.")

    house_score = weighted_sum / membership_sum

    return house_score, output_strengths, active_rules

def fuzzify_interest(interest):
    """Faiz oranının kategori üyeliklerini hesaplar."""

    return {
        "Low": trapezoidal_membership(
            interest, 0, 0, 2, 5
        ),
        "Medium": trapezoidal_membership(
            interest, 2, 4, 6, 8
        ),
        "High": trapezoidal_membership(
            interest, 6, 8.5, 10, 10
        ),
    }


def credit_membership(amount, category):
    """Kredi çıktı kümesinin belirtilen tutardaki üyeliği."""

    if category == "Very_low":
        return trapezoidal_membership(
            amount, 0, 0, 0, 125000
        )

    if category == "Low":
        return triangular_membership(
            amount, 0, 125000, 250000
        )

    if category == "Medium":
        return triangular_membership(
            amount, 125000, 250000, 375000
        )

    if category == "High":
        return triangular_membership(
            amount, 250000, 375000, 500000
        )

    if category == "Very_high":
        return trapezoidal_membership(
            amount, 375000, 500000, 500000, 500000
        )

    raise ValueError(f"Bilinmeyen kredi kategorisi: {category}")

def evaluate_credit(income, interest, applicant_score, house_score):
    """Mamdani yöntemiyle dolar cinsinden kredi tutarı hesaplar."""

    if not 0 <= income <= 100000:
        raise ValueError("Gelir 0–100000 dolar arasında olmalıdır.")

    if not 0 <= interest <= 10:
        raise ValueError("Faiz oranı 0–10 arasında olmalıdır.")

    if not 0 <= applicant_score <= 10:
        raise ValueError("Başvuran puanı 0–10 arasında olmalıdır.")

    if not 0 <= house_score <= 10:
        raise ValueError("Ev puanı 0–10 arasında olmalıdır.")

    memberships = {
        "Income": fuzzify_income(income),
        "Interest": fuzzify_interest(interest),

        "Applicant": {
            category: applicant_membership(
                applicant_score, category
            )
            for category in ["Low", "Medium", "High"]
        },

        "House": {
            category: house_membership(
                house_score, category
            )
            for category in [
                "Very_low", "Low", "Medium", "High", "Very_high"
            ]
        },
    }

    output_strengths = {
        "Very_low": 0.0,
        "Low": 0.0,
        "Medium": 0.0,
        "High": 0.0,
        "Very_high": 0.0,
    }

    active_rules = []

    for rule_number, rule in enumerate(CREDIT_RULES, start=1):
        conditions, output_category = rule
        condition_degrees = []

        for variable, category in conditions:
            degree = memberships[variable][category]
            condition_degrees.append(degree)

        strength = min(condition_degrees)

        output_strengths[output_category] = max(
            output_strengths[output_category],
            strength,
        )

        if strength > 0:
            active_rules.append((rule_number, strength))

    sample_count = 2000
    step = 500000 / sample_count

    weighted_sum = 0.0
    membership_sum = 0.0

    for i in range(sample_count):
        amount = (i + 0.5) * step
        combined_membership = 0.0

        for category, strength in output_strengths.items():
            original_membership = credit_membership(
                amount, category
            )

            clipped_membership = min(
                strength, original_membership
            )

            combined_membership = max(
                combined_membership, clipped_membership
            )

        weighted_sum += amount * combined_membership
        membership_sum += combined_membership

    if membership_sum == 0:
        raise ValueError("Hiçbir kredi kuralı çıktı üretmedi.")

    credit_amount = weighted_sum / membership_sum

    return credit_amount, output_strengths, active_rules
