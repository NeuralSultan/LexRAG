
import unicodedata

# Arabic combining marks and related Unicode marks
def is_mark(char: str) -> bool:
    return unicodedata.category(char).startswith("M")


# Private Use Area mappings identified in the PDF QA report
PUA = {
    "\uE821": "\u064F",  # damma
    "\uE823": "\u064B",  # fathatan
    "\uE825": "\u0651",  # shadda
}


if __name__ == "__main__":
    print("geom.py loaded successfully")

    for char, replacement in PUA.items():
        print(
            f"U+{ord(char):04X} -> "
            f"U+{ord(replacement):04X}"
        )

    print("Combining mark test:", is_mark("\u064E"))
    print("Regular letter test:", is_mark("ب"))
