from .cache import set_cache
def generate_disjoint_ranges_no_overlap(limit=10_000_000, base0=1, percent=0.03):
    r = (1 + percent) / (1 - percent)
    ranges = []

    n = 0
    previous_high = 0
    previous_base = 0

    while True:
        base = int(base0 * (r ** n))
        if base <= previous_base:
            n += 1
            continue

        low = max(previous_high + 1, int(base * (1 - percent)))
        high = int(base * (1 + percent))

        if low > limit:
            break

        if high > limit:
            high = limit

        if low > high:
            break

        label = f"{low}-{high}"
        ranges.append((low, high, label))

        previous_high = high
        previous_base = base
        n += 1

    return tuple(ranges)

# Глобальный кортеж диапазонов (создаём один раз)
RANGES = generate_disjoint_ranges_no_overlap()

def create_range_keys(ttl=3600*24):
    for key in RANGES:
        label = key[2]
        set_cache(key=label, value ="empty", expire_seconds=ttl)

def find_cache_key_for_number(number):
    # Поиск локально в RANGES
    for low, high, key in RANGES:
        if low <= number <= high:
            return key
    return key if key in RANGES[-1] else None

