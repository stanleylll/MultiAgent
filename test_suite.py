import urllib.request
import json
import time

BASE_URL = "http://localhost:8000"

def run_test(name, endpoint, payload=None, method="POST"):
    print(f"\n--- [TEST] {name} ---")
    url = f"{BASE_URL}{endpoint}"
    
    try:
        if method == "POST":
            data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(
                url, data=data, 
                headers={"Content-Type": "application/json", "User-Agent": "TestClient"}
            )
        else:
            req = urllib.request.Request(url, headers={"User-Agent": "TestClient"})

        start_time = time.time()
        with urllib.request.urlopen(req) as response:
            body = response.read().decode("utf-8")
            elapsed = time.time() - start_time
            
            print(f"Status: {response.getcode()} (Time: {elapsed:.2f}s)")
            try:
                data = json.loads(body)
                # Print a summarized version to avoid flooding console
                if "answer" in data:
                    print(f"Answer:\n{data['answer']}")
                if "tcl_script" in data and data['tcl_script']:
                    print(f"\nTcl Script Generated:\n{data['tcl_script']}")
                if "analysis" in data:
                    print(f"Analysis: {data['analysis']}")
            except:
                print(f"Response: {body}")
                
    except urllib.error.HTTPError as e:
        print(f"HTTP Error: {e.code} - {e.read().decode('utf-8')}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    # Test 1: DFT Configuration (Scan Chain)
    run_test(
        "DFT Configuration", 
        "/ask", 
        {"question": "How do I configure the test protocol for scan insertion?"}
    )

    # Test 2: Environment Setup (Libraries)
    run_test(
        "Environment Setup", 
        "/ask", 
        {"question": "How to specify the target library?"}
    )

    # Test 3: Hierarchy Optimization (Flattening)
    run_test(
        "Hierarchy Optimization", 
        "/ask", 
        {"question": "What command should I use to flatten the design hierarchy?"}
    )

    # Test 4: User Profile Analysis
    print("\n(Waiting 2 seconds before analysis...)")
    time.sleep(2)
    run_test(
        "User History Analysis", 
        "/analyze_user?project_id=default",
        method="GET"
    )
