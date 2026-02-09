import requests
import time

BASE_URL = "http://127.0.0.1:5000"

def test_isolation():
    print("Testing Session Isolation...")
    
    # 1. User A Login
    print("\n[User A] Logging in...")
    try:
        resp_a = requests.post(f"{BASE_URL}/api/auth/login", json={"username": "user", "password": "user123"})
        data_a = resp_a.json()
        token_a = data_a['token']
        sid_a = data_a['user']['session_id']
        print(f"[User A] SID: {sid_a}")
    except Exception as e:
        print(f"Failed to connect (ensure server is running): {e}")
        return

    # 2. User B Login (Same credentials, should get new session)
    print("\n[User B] Logging in...")
    resp_b = requests.post(f"{BASE_URL}/api/auth/login", json={"username": "user", "password": "user123"})
    data_b = resp_b.json()
    token_b = data_b['token']
    sid_b = data_b['user']['session_id']
    print(f"[User B] SID: {sid_b}")
    
    if sid_a == sid_b:
        print("❌ FAIL: Session IDs are identical!")
        return
    else:
        print("✅ PASS: Session IDs are unique.")

    # 3. User A redeems coupon (Balance 100 -> 0)
    print("\n[User A] Redeeming coupon...")
    headers_a = {"Authorization": f"Bearer {token_a}"}
    requests.post(f"{BASE_URL}/api/coupons/redeem", headers=headers_a)
    
    bal_a = requests.get(f"{BASE_URL}/api/user/balance", headers=headers_a).json()['balance']
    print(f"[User A] Balance: {bal_a}")
    
    # 4. User B checks balance (Should still be 100)
    print("\n[User B] Checking balance...")
    headers_b = {"Authorization": f"Bearer {token_b}"}
    bal_b = requests.get(f"{BASE_URL}/api/user/balance", headers=headers_b).json()['balance']
    print(f"[User B] Balance: {bal_b}")
    
    if bal_a == 0 and bal_b == 100:
        print("✅ PASS: Balances are isolated.")
    else:
        print(f"❌ FAIL: Isolation failed (A:{bal_a}, B:{bal_b})")

if __name__ == "__main__":
    test_isolation()
