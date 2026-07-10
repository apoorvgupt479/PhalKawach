import os
import sys
import json
import time
import urllib.request
import websocket

def get_streamlit_ws_url():
    try:
        response = urllib.request.urlopen("http://127.0.0.1:9222/json")
        targets = json.loads(response.read().decode())
        for target in targets:
            if "localhost:8501" in target.get("url", "") or "FasalDacsaab" in target.get("title", ""):
                return target.get("webSocketDebuggerUrl")
    except Exception as e:
        print(f"Error fetching Chrome targets: {e}")
    return None

def send_cdp_cmd(ws, method, params=None, cmd_id=1):
    payload = {
        "id": cmd_id,
        "method": method,
        "params": params or {}
    }
    ws.send(json.dumps(payload))
    
    # Wait for the response corresponding to cmd_id
    while True:
        res = json.loads(ws.recv())
        if res.get("id") == cmd_id:
            return res
        # Also print console messages if any
        if res.get("method") == "Runtime.consoleAPICalled":
            print(f"[Console] {res['params']['args'][0].get('value')}")

def main():
    ws_url = get_streamlit_ws_url()
    if not ws_url:
        print("Failed to find active Streamlit tab in Chrome.")
        sys.exit(1)
        
    print(f"Connecting to Chrome DevTools WebSocket: {ws_url}")
    ws = websocket.create_connection(ws_url, suppress_origin=True)
    
    # Setup directories
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    docs_dir = os.path.join(base_dir, "docs")
    os.makedirs(docs_dir, exist_ok=True)
    
    img_path = os.path.join(base_dir, "leaf_000.jpg")
    if not os.path.exists(img_path):
        print(f"Test image not found at {img_path}")
        sys.exit(1)
        
    # Enable necessary domains
    send_cdp_cmd(ws, "Page.enable", cmd_id=1)
    send_cdp_cmd(ws, "DOM.enable", cmd_id=2)
    send_cdp_cmd(ws, "Runtime.enable", cmd_id=3)
    
    # Initialize the DOM document tree (critical for requesting nodeIds)
    send_cdp_cmd(ws, "DOM.getDocument", {}, cmd_id=10)
    
    print("Uploading file to Streamlit file uploader...")
    # Evaluate JS to find file input and get its remote object ID
    js_eval = send_cdp_cmd(ws, "Runtime.evaluate", {
        "expression": "document.querySelector('input[type=\"file\"]')",
        "returnByValue": False
    }, cmd_id=4)
    
    result = js_eval.get("result", {})
    obj_id = result.get("result", {}).get("objectId")
    if not obj_id:
        print("Could not find file input element on page. Is the page fully loaded?")
        ws.close()
        sys.exit(1)
        
    # Request the nodeId for this object
    dom_node = send_cdp_cmd(ws, "DOM.requestNode", {
        "objectId": obj_id
    }, cmd_id=5)
    
    node_id = dom_node.get("result", {}).get("nodeId")
    if not node_id:
        print("Failed to request nodeId from remote object ID.")
        ws.close()
        sys.exit(1)
        
    # Set the file path
    print(f"Uploading file: {img_path}")
    send_cdp_cmd(ws, "DOM.setFileInputFiles", {
        "nodeId": node_id,
        "files": [img_path]
    }, cmd_id=6)
    
    # Wait for diagnosis engine to run model, compute Grad-CAM, and render UI
    print("Waiting for predictions and explainability maps to render (5 seconds)...")
    time.sleep(5)
    
    # Capture diagnostics screenshot
    print("Capturing diagnosis engine tab screenshot...")
    screenshot_res = send_cdp_cmd(ws, "Page.captureScreenshot", {
        "format": "png"
    }, cmd_id=7)
    
    data_b64 = screenshot_res.get("result", {}).get("data")
    if data_b64:
        import base64
        save_path = os.path.join(docs_dir, "diagnostics_view.png")
        with open(save_path, "wb") as f:
            f.write(base64.b64decode(data_b64))
        print(f"Saved diagnostics screenshot to: {save_path}")
    else:
        print("Failed to capture diagnostics screenshot.")
        
    # Switch to tab 2: Dataset Explorer
    print("Switching to Dataset Explorer tab...")
    send_cdp_cmd(ws, "Runtime.evaluate", {
        "expression": "document.querySelectorAll('[role=\"tab\"]')[1].click()"
    }, cmd_id=8)
    
    # Wait for Dataset Explorer charts to render
    print("Waiting for Dataset Explorer metrics to load (3 seconds)...")
    time.sleep(3)
    
    # Capture metrics screenshot
    print("Capturing metrics explorer tab screenshot...")
    screenshot_res2 = send_cdp_cmd(ws, "Page.captureScreenshot", {
        "format": "png"
    }, cmd_id=9)
    
    data_b64_2 = screenshot_res2.get("result", {}).get("data")
    if data_b64_2:
        import base64
        save_path2 = os.path.join(docs_dir, "metrics_explorer.png")
        with open(save_path2, "wb") as f:
            f.write(base64.b64decode(data_b64_2))
        print(f"Saved metrics explorer screenshot to: {save_path2}")
    else:
        print("Failed to capture metrics screenshot.")
        
    ws.close()
    print("Screenshots captured successfully.")

if __name__ == "__main__":
    main()
