"""測試物件：封裝元素的定位方式與定位值。
TestObject: holds the locator strategy and locator value of an element.
"""
from selenium.webdriver.common.by import By

# 可用的定位方式清單
# List of available locator strategies
# Selenium's ``By`` also has methods (``register_custom_finder`` ...); only its string constants are strategies.
type_list = [attr for attr in dir(By) if not attr.startswith('_') and isinstance(getattr(By, attr), str)]


def normalise_strategy(strategy: str) -> str:
    """
    將定位方式的各種寫法統一成 ``By`` 的名稱
    The ``By`` name for any spelling of a strategy: ``"css selector"``, ``"css_selector"`` and
    ``"CSS_SELECTOR"`` all give ``"CSS_SELECTOR"``. An unknown strategy is returned in the same form.
    """
    return strategy.strip().upper().replace(" ", "_")


class TestObject:
    """
    測試物件類別，用來封裝定位資訊
    TestObject class, used to encapsulate locator information
    """

    # Tell pytest this is a domain class, not a test container.
    __test__ = False

    def __init__(self, test_object_name: str, object_type: str | None):
        # 測試物件的定位方式 (必須在 type_list 中)
        # Locator type of the test object (must be in type_list)
        if not isinstance(object_type, str):
            raise TypeError(f"Invalid locator type: {object_type}")
        self.test_object_type: str = object_type

        # 測試物件名稱 (實際的定位值，例如元素 ID 或 XPath)
        # Locator value of the test object (e.g., element ID or XPath)
        self.test_object_name: str = test_object_name

        # 驗證定位方式是否合法
        # Validate locator type
        if normalise_strategy(self.test_object_type) not in type_list:
            raise TypeError(f"Invalid locator type: {self.test_object_type}")

    @property
    def by(self) -> str:
        """
        Selenium 使用的定位方式值
        The value Selenium takes for the strategy, such as ``"css selector"`` for ``"CSS_SELECTOR"``.
        """
        return getattr(By, normalise_strategy(self.test_object_type))


def create_test_object(object_type: str, test_object_name: str) -> TestObject:
    """
    建立一個新的測試物件
    Create a new TestObject

    :param object_type: 測試物件的定位方式 (必須在 type_list 中)
                        Locator type (must be in type_list)
    :param test_object_name: 測試物件名稱 (定位值)
                             Locator value
    :return: TestObject 實例 / TestObject instance
    """
    return TestObject(test_object_name, object_type)


def get_test_object_type_list() -> list:
    """
    取得所有可用的定位方式
    Get all available locator strategies

    :return: 包含所有定位方式的清單
             List of available locator strategies
    """
    return type_list
