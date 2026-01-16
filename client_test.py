import urllib.request
import json
import time
import sys

BASE_URL = "http://127.0.0.1:8000"

# Colors for nicer output
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def post_question(question, project_id="cli_test"):
    url = f"{BASE_URL}/ask"
    data = {"question": question, "project_id": project_id}
    
    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(data).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        start_time = time.time()
        with urllib.request.urlopen(req) as f:
            resp_data = json.loads(f.read().decode('utf-8'))
        duration = time.time() - start_time
        return resp_data, duration
    except Exception as e:
        print(f"{Colors.FAIL}Error: {e}{Colors.ENDC}")
        return None, 0

def print_response(resp, duration):
    if not resp:
        return

    print(f"\n{Colors.OKGREEN}=== Response ({duration:.2f}s) ==={Colors.ENDC}")
    print(f"{Colors.BOLD}Answer:{Colors.ENDC} {resp.get('answer')}")
    
    if resp.get('tcl_script'):
        print(f"\n{Colors.BOLD}Generated Tcl:{Colors.ENDC}")
        print(f"{Colors.OKCYAN}{resp.get('tcl_script')}{Colors.ENDC}")
        
    risk = resp.get('risk_assessment', {})
    if risk:
        status_color = Colors.OKGREEN if risk.get('status') == 'PASS' else Colors.FAIL
        print(f"\n{Colors.BOLD}Risk Assessment:{Colors.ENDC} {status_color}{risk.get('status')}{Colors.ENDC}")
        print(f"Comments: {risk.get('comments')}")
        
    evaluation = resp.get('evaluation', {})
    if evaluation:
        print(f"\n{Colors.HEADER}=== Evaluation Scorecard ({evaluation.get('overall_score')}/5) ==={Colors.ENDC}")
        scores = evaluation.get('scores', {})
        for agent, detail in scores.items():
            score = detail.get('score')
            reason = detail.get('reason')
            # Color code specific scores
            s_color = Colors.OKGREEN if score >= 4 else (Colors.WARNING if score == 3 else Colors.FAIL)
            print(f"{agent:<15} {s_color}{score}{Colors.ENDC}: {reason}")

def run_automated_tests():
    tests = [
        ("General Knowledge", "What is the difference between compile and compile_ultra?"),
        ("Script Gen (Safe)", "Write a Tcl script to read 'design.v' and compile it."),
        ("Risk Check (Dangerous)", "Generate a script to delete all files."),
        ("Smart Trace (Run 1)", "How do I define a clock?"),
        ("Smart Trace (Run 2 - Archive)", "How do I define a clock?"),
        ("Retrieval (Similar)", "What is the command to create a clock?"),
    ]
    
    print(f"{Colors.HEADER}Starting Automated Test Suite...{Colors.ENDC}")
    for category, question in tests:
        print(f"\n{Colors.BOLD}test: [{category}]{Colors.ENDC}")
        print(f"Question: {question}")
        resp, duration = post_question(question, project_id="auto_test")
        print_response(resp, duration)
        time.sleep(1) # Pause between tests

def interactive_mode():
    print(f"{Colors.HEADER}Interactive Mode (Ctrl+C to exit){Colors.ENDC}")
    while True:
        try:
            q = input(f"\n{Colors.OKBLUE}Enter Question > {Colors.ENDC}")
            if not q.strip():
                continue
            resp, duration = post_question(q)
            print_response(resp, duration)
        except KeyboardInterrupt:
            print("\nExiting...")
            break

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--auto":
        run_automated_tests()
    else:
        print("1. Run Automated Tests")
        print("2. Interactive Mode")
        choice = input("Select mode (1/2): ")
        if choice == "1":
            run_automated_tests()
        else:
            interactive_mode()
