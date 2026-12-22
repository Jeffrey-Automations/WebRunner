"""The capabilities of each browser the manual names, for a Selenium Grid (run as a script by the integration job)."""
from je_web_runner import get_desired_capabilities
from je_web_runner import get_desired_capabilities_keys

BROWSER_NAMES = {"firefox": "firefox", "chrome": "chrome", "edge": "MicrosoftEdge", "safari": "safari"}

if __name__ == "__main__":
    names = set(get_desired_capabilities_keys())
    if not names >= set(BROWSER_NAMES):
        raise SystemExit(f"missing browsers: {sorted(set(BROWSER_NAMES) - names)}")
    for name, browser_name in BROWSER_NAMES.items():
        capabilities = get_desired_capabilities(name)
        print(name, capabilities)
        if capabilities["browserName"] != browser_name:
            raise SystemExit(f"{name}: browserName is {capabilities['browserName']!r}, not {browser_name!r}")
