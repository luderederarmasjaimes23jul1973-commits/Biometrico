"""
Simple test script to verify SDK initialization
"""

import sys
sys.path.insert(0, '.')

from sdk_wrapper import FaceSDK, DermalogSDKError

def test_sdk():
    print("=" * 60)
    print("  DERMALOG Face SDK - Test Script")
    print("=" * 60)
    
    print("\n[1] Creating FaceSDK instance...")
    sdk = FaceSDK()
    
    print("\n[2] Initializing SDK components...")
    if sdk.initialize():
        print("\n[SUCCESS] SDK initialized correctly!")
        
        versions = sdk.get_versions()
        print("\n[3] SDK Versions:")
        print(f"    - ImageExchange:   {versions['ImageExchange']}")
        print(f"    - FaceDetection:   {versions['FaceDetection']}")
        print(f"    - FaceRecognition: {versions['FaceRecognition']}")
        
        print("\n[4] Uninitializing SDK...")
        sdk.uninitialize()
        
        print("\n" + "=" * 60)
        print("  TEST PASSED - SDK is working correctly!")
        print("=" * 60)
        return True
    else:
        print("\n[FAILED] SDK initialization failed!")
        print("\nPossible causes:")
        print("  - DERMALOG SDK not properly installed")
        print("  - Missing license file")
        print("  - DLL files not found")
        return False


if __name__ == '__main__':
    success = test_sdk()
    input("\nPress Enter to exit...")
    sys.exit(0 if success else 1)
