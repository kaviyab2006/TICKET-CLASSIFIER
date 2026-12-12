from src.extract import extract
from src.preprocess import clean
from src.urgency import urgency


def test_urgency_levels():
    assert urgency("Fix this immediately")[0] == "High"
    assert urgency("The app is not working")[0] == "Medium"
    assert urgency("What are your hours?")[0] == "Low"


def test_negated_keyword():
    assert urgency("This is not urgent")[0] == "Low"


def test_extract_and_clean():
    assert extract("Order #48213: my laptop broke") == {
        "order_ids": ["48213"], "products": ["laptop"]}
    assert clean("Cancel {{Order Number}} NOW 123!") == "cancel now"


if __name__ == "__main__":
    test_urgency_levels()
    test_negated_keyword()
    test_extract_and_clean()
    print("All tests passed")
