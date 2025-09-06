import xml.etree.ElementTree as ET
import requests
import sys

# Replace this with your Microsoft Teams webhook URL
TEAMS_WEBHOOK_URL = "https://sasoffice365.webhook.office.com/webhookb2/53a38f27-e83e-4a0f-9885-038a491dd89e@b1c14d5c-3625-45b3-a430-9552373a0c2f/IncomingWebhook/d4bee147b12b45209280ff361547a14c/88df5be3-0b4c-4c4d-af93-8ab06ba40392/V2Z8e4DXXFvCcsH8H2umtJSrYmm_ES6x0cTZM2skZh8ew1"

# API Test suite with test case for Data validation
TARGET_TESTCASES_BY_SUITE = {
    "P1_local": [
        "Check if abt matches with benchmark abt",
        "Get P1 PD SCR matched ABT from Data Explorer",
        "Get P1 PD ACT matched ABT from Data Explorer",
        "Get_P1_PD_BKTFEED_matched_ABT",
        "Get_P1_PD_BKTFACT_matched_ABT"
    ],
    "P2": [
        "Get_P2_LGD_matched_ABT"
    ],
    "MI_P2": [
        "Get_P2_LGD_matched_ABT"
    ],
    "P1_RegressionTesting": [
        "Get_P1_REGRESSION_PD_matched_ABT"
    ]
}

def parse_report(file_path, suite_name):
    target_tests = TARGET_TESTCASES_BY_SUITE.get(suite_name)
    if not target_tests:
        print(f"Skipping: Test suite '{suite_name}' is not configured for monitoring.")
        return []

    failed_tests = []
    found_suite = False

    try:
        tree = ET.parse(file_path)
        root = tree.getroot()

        for testsuite in root.iter("testsuite"):
            if testsuite.attrib.get("name") != suite_name:
                continue
            found_suite = True
            for testcase in testsuite.findall("testcase"):
                name = testcase.attrib.get("name")
                if name in target_tests and testcase.find("failure") is not None:
                    failed_tests.append(name)

        if not found_suite:
            print(f"Test suite '{suite_name}' not found in the report.")

        return failed_tests

    except Exception as e:
        print(f"Error parsing XML or file not found: {e}")
        sys.exit(1)

def notify_teams(suite_name, failed_tests, file_path):
    if not failed_tests:
        print(f"No Data benchmark failures detected in '{suite_name}'.")
        return
    alert_text = (
            "<b>!!! Alert !!!</b><br><br>"
            "Hi Everyone,<br><br>"
            f"There is/are <b>Data Benchmark Failures</b> in `{suite_name}` API Automation Suite.<br><br>"
            "<b>Failed Testcases:</b><br>" +
            "<br>".join(f"- {test}" for test in failed_tests)+"<br>"+
	    f"<br><b>Report Path:</b> <code>{file_path}</code><br>" +
            "<br><b>CC (Action Required):</b>  atharva.deshmukh@sas.com"
    )

    message = {
        "@type": "MessageCard",
        "@context": "https://schema.org/extensions",
        "summary": f"Data Benchmark Test Failures in {suite_name}",
        "themeColor": "FF0000",
        "title": f"Data Benchmark Failures in API Test Suite: {suite_name} <br><br>",
        "text": alert_text
    }
    response = requests.post(TEAMS_WEBHOOK_URL, json=message)
    if response.status_code != 200:
        print(f"Failed to send Teams notification: {response.status_code} {response.text}")
        sys.exit(1)
    else:
        print("Teams notification sent successfully.")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python notify_test_failures.py <xunit-report.xml> <test-suite-name>")
        sys.exit(1)

    report_path = sys.argv[1]
    suite_name = sys.argv[2]

    failures = parse_report(report_path, suite_name)
    notify_teams(suite_name, failures, report_path)
