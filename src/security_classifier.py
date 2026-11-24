
#Translate Biscuit's security labels into readable categories
SECURITY_NAMES = {
    "WPA2_PSK": "WPA2 Personal",
    "WPA2_ENTERPRISE": "WPA2 Enterprise",
    "WPA2_WPA3_PSK": "WPA2/WPA3 Personal",
    "WPA3_PSK": "WPA3 Personal",
    "WPA3_ENTERPRISE": "WPA3 Enterprise",
    "WPA2": "WPA2 (unspecified)",
    "WPA3": "WPA3 (unspecified)",
    "OWE": "Enhanced Open (OWE)",
    "OPEN": "Open",
    "WEP": "WEP",
    "UNDEFINED": "Undefined"
}


def classify_security(raw_security):
    #Remove brackets, whitespace, and differences in capitalization
    cleaned = raw_security.strip().strip("[]").upper()

    #Return the readable security category
    return SECURITY_NAMES.get(
        cleaned, "Other / Unrecognized"
    )


def requires_review(security):
    review_categories = {
        "Open",
        "WEP",
        "Undefined",
        "Other / Unrecognized"
    }

    return security in review_categories


#Test the functions when this file is run directly
if __name__ == "__main__":
    print(classify_security("[WPA2_PSK]"))
    print(classify_security("[OPEN]"))
    print(requires_review("Open"))
