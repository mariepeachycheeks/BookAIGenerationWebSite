"""
Script de test pour vérifier la connexion à LM Studio
"""
import requests

def test_lm_studio():
    """Test de connexion à LM Studio"""
    url = "http://127.0.0.1:1234/v1/models"

    print("🔗 Testing LM Studio connection...")
    print(f"   URL: {url}")

    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()

        data = response.json()
        print("\n✅ LM Studio is accessible!")
        print(f"   Status: {response.status_code}")
        print(f"   Available models:")

        if 'data' in data:
            for model in data['data']:
                print(f"      - {model.get('id', 'Unknown')}")
        else:
            print(f"   Response: {data}")

        return True

    except requests.exceptions.ConnectionError:
        print("\n❌ Cannot connect to LM Studio")
        print("   Make sure LM Studio is running on port 1234")
        print("   Steps:")
        print("   1. Open LM Studio")
        print("   2. Load a model (e.g., qwen2.5:latest)")
        print("   3. Go to 'Developer' > 'Start Server'")
        return False

    except requests.exceptions.Timeout:
        print("\n❌ Connection timeout")
        print("   LM Studio might be starting up...")
        return False

    except Exception as e:
        print(f"\n❌ Error: {e}")
        return False

if __name__ == "__main__":
    test_lm_studio()
