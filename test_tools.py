
from tools import execute_tool


# -------------------------------
# Calculator Tests
# -------------------------------

print("\n========== CALCULATOR TESTS ==========")

print(execute_tool("calculator", "25 * 4"))
print(execute_tool("calculator", "100 / 5"))
print(execute_tool("calculator", "10 / 0"))


# -------------------------------
# Country API Tests
# -------------------------------

print("\n========== COUNTRY API TESTS ==========")

countries = [
    "Pakistan",
    "India",
    "United States",
    "United Kingdom",
    "Germany",
    "Japan",
    "China",
    "Australia",
    "Canada",
    "South Korea",
    "New Zealand",
    "United Arab Emirates"
]

for country in countries:

    print("\n====================================")
    print("Country:", country)
    print("====================================")

    result = execute_tool("country_api", country)

    if result["success"]:

        data = result["data"]

        print("Country:", data["country"])
        print("Capital:", data["capital"])
        print("Region:", data["region"])
        print("Population:", data["population"])
        print("Area:", data["area_km2"], "km2")

        print("Languages:")

        if data["languages"]:
            for language in data["languages"]:
                print(" -", language)
        else:
            print(" - Not available")

        print("Currencies:")

        if data["currencies"]:
            for currency in data["currencies"]:
                print(" -", currency)
        else:
            print(" - Not available")

    else:
        print("Error:", result["error"])


# -------------------------------
# Invalid Country Test
# -------------------------------

print("\n========== INVALID COUNTRY TEST ==========")

print(execute_tool("country_api", "InvalidCountry123"))


# -------------------------------
# Invalid Tool Test
# -------------------------------

print("\n========== INVALID TOOL TEST ==========")

print(execute_tool("unknown", "test"))
