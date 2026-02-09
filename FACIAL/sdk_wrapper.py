"""
DERMALOG Face SDK Python Wrapper
Provides Python bindings for Face Detection and Recognition using ctypes
Author: Generated for DERMALOG Face SDK 6.11.0
"""

import ctypes
from ctypes import (
    c_void_p, c_char_p, c_wchar_p, c_int, c_long, c_uint16, c_double, c_float,
    POINTER, byref, c_size_t, Structure, c_ubyte
)
import os
from pathlib import Path

# Constants from the SDK
FPC_SUCCESS = 0
FPC_ERROR_NO_LICENCE = -1000
FPC_ERROR_TEMPLATE_SIZE = 1111

# SDK Directory
SDK_PATH = Path(r"C:\Program Files\DERMALOG\Dermalog Face SDK 6.11.0")

# ComponentSystem path (where native DLLs are installed)
COMPONENT_SYSTEM_PATH = Path(r"C:\Program Files\Dermalog\ComponentSystem")


class DDEBoundingBox(Structure):
    """Structure for face bounding box"""
    _pack_ = 1
    _fields_ = [
        ("x", c_double),
        ("y", c_double),
        ("width", c_double),
        ("height", c_double),
        ("confidence", c_double),
        ("angle", c_double),
        ("total", c_uint16),
    ]


class DDEKeyPoint(Structure):
    """Structure for facial keypoints/landmarks"""
    _pack_ = 1
    _fields_ = [
        ("x", c_double),
        ("y", c_double),
        ("z", c_double),
        ("accuracy", c_double),
        ("occlusion", c_double),
        ("total", c_uint16),
    ]


class DDEPose(Structure):
    """Structure for face pose (roll, pitch, yaw)"""
    _pack_ = 1
    _fields_ = [
        ("roll", c_double),
        ("pitch", c_double),
        ("yaw", c_double)
    ]


class DermalogSDKError(Exception):
    """Exception for SDK errors"""
    def __init__(self, error_code, message=""):
        self.error_code = error_code
        self.message = message
        super().__init__(f"SDK Error {error_code}: {message}")


def find_dll(dll_name):
    """Search for DLL in multiple locations"""
    search_paths = [
        COMPONENT_SYSTEM_PATH,  # Main ComponentSystem directory
        COMPONENT_SYSTEM_PATH / ".Net" / "netstandard2.0",
        SDK_PATH / "tutorial" / "DermalogFaceDetection2" / "bin" / "x64",
        SDK_PATH / "tutorial" / "DermalogFaceRecognition3" / "bin" / "x64",
    ]
    for path in search_paths:
        dll_path = path / dll_name
        if dll_path.exists():
            return str(dll_path)
    return None


class ImageExchange:
    """Wrapper for DermalogImageExchange library"""
    
    def __init__(self):
        self._dll = None
        self._initialized = False
        self._load_library()
    
    def _load_library(self):
        dll_path = find_dll("DermalogImageExchange.dll")
        if dll_path:
            try:
                dll_dir = os.path.dirname(dll_path)
                os.add_dll_directory(dll_dir)
                # prefer stdcall (__stdcall) on Windows
                try:
                    self._dll = ctypes.WinDLL(dll_path)
                except Exception:
                    self._dll = ctypes.CDLL(dll_path)
            except OSError as e:
                raise DermalogSDKError(-1, f"Could not load DermalogImageExchange.dll: {e}")
        else:
            raise DermalogSDKError(-1, "Could not find DermalogImageExchange.dll")
        self._setup_functions()
    
    def _setup_functions(self):
        self._dll.DIEInitialize.argtypes = [c_char_p]
        self._dll.DIEInitialize.restype = c_long
        self._dll.DIEUninitialize.argtypes = []
        self._dll.DIEUninitialize.restype = c_long
        self._dll.DIECreateImage.argtypes = [POINTER(c_void_p)]
        self._dll.DIECreateImage.restype = c_long
        self._dll.DIEDestroyHandle.argtypes = [POINTER(c_void_p)]
        self._dll.DIEDestroyHandle.restype = c_long
        # DIELoadImageFromFile may be exported with different suffixes (A/W) or without suffix on some builds.
        # Try the common variants and store a reference to the available function in self._load_image_from_file
        if hasattr(self._dll, 'DIELoadImageFromFileA'):
            self._dll.DIELoadImageFromFileA.argtypes = [c_void_p, c_char_p]
            self._dll.DIELoadImageFromFileA.restype = c_long
            self._load_image_from_file = self._dll.DIELoadImageFromFileA
            self._load_image_is_wide = False
        elif hasattr(self._dll, 'DIELoadImageFromFileW'):
            self._dll.DIELoadImageFromFileW.argtypes = [c_void_p, c_wchar_p]
            self._dll.DIELoadImageFromFileW.restype = c_long
            self._load_image_from_file = self._dll.DIELoadImageFromFileW
            self._load_image_is_wide = True
        elif hasattr(self._dll, 'DIELoadImageFromFile'):
            self._dll.DIELoadImageFromFile.argtypes = [c_void_p, c_char_p]
            self._dll.DIELoadImageFromFile.restype = c_long
            self._load_image_from_file = self._dll.DIELoadImageFromFile
            self._load_image_is_wide = False
        else:
            # leave None; calling code will raise a descriptive error if used
            self._load_image_from_file = None

        # DIELoadImageFromMemory may not be present on all builds; set fallback if available
        if hasattr(self._dll, 'DIELoadImageFromMemory'):
            self._dll.DIELoadImageFromMemory.argtypes = [c_void_p, POINTER(c_ubyte), c_size_t, c_int]
            self._dll.DIELoadImageFromMemory.restype = c_long
            self._load_image_from_memory = self._dll.DIELoadImageFromMemory
        else:
            self._load_image_from_memory = None

        self._dll.DIEGetVersionA.argtypes = [c_char_p, POINTER(c_size_t)]
        self._dll.DIEGetVersionA.restype = c_long
        self._dll.DIEGetLastErrorMessageA.argtypes = []
        self._dll.DIEGetLastErrorMessageA.restype = c_char_p
    
    def initialize(self):
        result = self._dll.DIEInitialize(None)
        if result != FPC_SUCCESS:
            raise DermalogSDKError(result, self.get_last_error())
        self._initialized = True
        return result
    
    def uninitialize(self):
        if self._initialized:
            self._dll.DIEUninitialize()
            self._initialized = False
    
    def create_image(self):
        handle = c_void_p()
        result = self._dll.DIECreateImage(byref(handle))
        if result != FPC_SUCCESS:
            raise DermalogSDKError(result, self.get_last_error())
        return handle
    
    def destroy_handle(self, handle):
        return self._dll.DIEDestroyHandle(byref(handle))
    
    def load_image_from_file(self, handle, filepath):
        # Use the resolved function reference set at setup time, if available
        if getattr(self, '_load_image_from_file', None) is None:
            raise DermalogSDKError(-1, 'DIELoadImageFromFile function not available in loaded DLL')
        if getattr(self, '_load_image_is_wide', False):
            result = self._load_image_from_file(handle, filepath)
        else:
            result = self._load_image_from_file(handle, filepath.encode('utf-8'))
        if result != FPC_SUCCESS:
            raise DermalogSDKError(result, self.get_last_error())
        return result
    
    def load_image_from_memory(self, handle, image_data):
        data_array = (c_ubyte * len(image_data)).from_buffer_copy(image_data)
        result = self._dll.DIELoadImageFromMemory(handle, data_array, len(image_data), 0)
        if result != FPC_SUCCESS:
            raise DermalogSDKError(result, self.get_last_error())
        return result
    
    def get_version(self):
        size = c_size_t(0)
        result = self._dll.DIEGetVersionA(None, byref(size))
        if result == FPC_ERROR_TEMPLATE_SIZE:
            version = ctypes.create_string_buffer(size.value)
            result = self._dll.DIEGetVersionA(version, byref(size))
            if result == FPC_SUCCESS:
                return version.value.decode('utf-8')
        return "Unknown"
    
    def get_last_error(self):
        error = self._dll.DIEGetLastErrorMessageA()
        return error.decode('utf-8') if error else ""


class FaceDetection:
    """Wrapper for DermalogFaceDetection2 library"""
    
    def __init__(self):
        self._dll = None
        self._initialized = False
        self._load_library()
    
    def _load_library(self):
        dll_path = find_dll("DermalogFaceDetection2.dll")
        if dll_path:
            try:
                dll_dir = os.path.dirname(dll_path)
                os.add_dll_directory(dll_dir)
                # Prefer WinDLL (stdcall) for detection if available; fall back to CDLL
                try:
                    self._dll = ctypes.WinDLL(dll_path)
                except Exception:
                    self._dll = ctypes.CDLL(dll_path)
            except OSError as e:
                raise DermalogSDKError(-1, f"Could not load DermalogFaceDetection2.dll: {e}")
        else:
            raise DermalogSDKError(-1, "Could not find DermalogFaceDetection2.dll")
        self._setup_functions()
    
    def _setup_functions(self):
        self._dll.FD2Initialize.argtypes = [c_char_p]
        self._dll.FD2Initialize.restype = c_long
        self._dll.FD2Uninitialize.argtypes = []
        self._dll.FD2Uninitialize.restype = c_long
        self._dll.FD2CreateFaceDetector.argtypes = [POINTER(c_void_p)]
        self._dll.FD2CreateFaceDetector.restype = c_long
        self._dll.FD2DestroyHandle.argtypes = [POINTER(c_void_p)]
        self._dll.FD2DestroyHandle.restype = c_long
        self._dll.FD2FindFaceBoundingBoxes.argtypes = [c_void_p, c_void_p, POINTER(c_uint16)]
        self._dll.FD2FindFaceBoundingBoxes.restype = c_long
        self._dll.FD2GetFaces.argtypes = [c_void_p, POINTER(DDEBoundingBox), c_uint16]
        self._dll.FD2GetFaces.restype = c_long
        self._dll.FD2FindKeyPoints.argtypes = [c_void_p, c_void_p, DDEBoundingBox, POINTER(c_uint16)]
        self._dll.FD2FindKeyPoints.restype = c_long
        self._dll.FD2GetKeyPoints.argtypes = [c_void_p, POINTER(DDEKeyPoint)]
        self._dll.FD2GetKeyPoints.restype = c_long
        self._dll.FD2FindFacePose.argtypes = [c_void_p, c_void_p, POINTER(DDEKeyPoint), c_int, POINTER(DDEPose)]
        self._dll.FD2FindFacePose.restype = c_long
        self._dll.FD2SetPropertyDoubleA.argtypes = [c_void_p, c_char_p, c_double]
        self._dll.FD2SetPropertyDoubleA.restype = c_long
        self._dll.FD2CheckFaceQuality.argtypes = [c_void_p, c_void_p, POINTER(DDEKeyPoint), POINTER(c_double)]
        self._dll.FD2CheckFaceQuality.restype = c_long
        self._dll.FD2GetVersionA.argtypes = [c_char_p, POINTER(c_size_t)]
        self._dll.FD2GetVersionA.restype = c_long
        self._dll.FD2GetLastErrorMessageA.argtypes = []
        self._dll.FD2GetLastErrorMessageA.restype = c_char_p
    
    def initialize(self):
        result = self._dll.FD2Initialize(None)
        if result != FPC_SUCCESS:
            raise DermalogSDKError(result, self.get_last_error())
        self._initialized = True
        return result
    
    def uninitialize(self):
        if self._initialized:
            self._dll.FD2Uninitialize()
            self._initialized = False
    
    def create_detector(self):
        handle = c_void_p()
        result = self._dll.FD2CreateFaceDetector(byref(handle))
        if result != FPC_SUCCESS:
            raise DermalogSDKError(result, self.get_last_error())
        return handle
    
    def destroy_handle(self, handle):
        return self._dll.FD2DestroyHandle(byref(handle))
    
    def set_min_face_size(self, handle, min_size=0.1):
        return self._dll.FD2SetPropertyDoubleA(handle, b"MinFaceWidth", min_size)
    
    def find_faces(self, detector_handle, image_handle):
        num_faces = c_uint16(0)
        result = self._dll.FD2FindFaceBoundingBoxes(detector_handle, image_handle, byref(num_faces))
        if result != FPC_SUCCESS:
            raise DermalogSDKError(result, self.get_last_error())
        return num_faces.value
    
    def get_faces(self, detector_handle, num_faces):
        boxes = (DDEBoundingBox * num_faces)()
        result = self._dll.FD2GetFaces(detector_handle, boxes, num_faces)
        if result != FPC_SUCCESS:
            raise DermalogSDKError(result, self.get_last_error())
        return list(boxes)
    
    def find_keypoints(self, detector_handle, image_handle, bounding_box):
        num_keypoints = c_uint16(0)
        result = self._dll.FD2FindKeyPoints(detector_handle, image_handle, bounding_box, byref(num_keypoints))
        if result != FPC_SUCCESS:
            raise DermalogSDKError(result, self.get_last_error())
        return num_keypoints.value
    
    def get_keypoints(self, detector_handle, num_keypoints):
        keypoints = (DDEKeyPoint * num_keypoints)()
        result = self._dll.FD2GetKeyPoints(detector_handle, keypoints)
        if result != FPC_SUCCESS:
            raise DermalogSDKError(result, self.get_last_error())
        return list(keypoints)
    
    def find_pose(self, detector_handle, image_handle, keypoints, algorithm=1):
        kp_array = (DDEKeyPoint * len(keypoints))(*keypoints)
        pose = DDEPose()
        result = self._dll.FD2FindFacePose(detector_handle, image_handle, kp_array, algorithm, byref(pose))
        if result != FPC_SUCCESS:
            raise DermalogSDKError(result, self.get_last_error())
        return pose
    
    def check_face_quality(self, detector_handle, image_handle, keypoints):
        kp_array = (DDEKeyPoint * len(keypoints))(*keypoints)
        quality = c_double(0)
        result = self._dll.FD2CheckFaceQuality(detector_handle, image_handle, kp_array, byref(quality))
        if result != FPC_SUCCESS:
            return -1
        return quality.value
    
    def get_version(self):
        size = c_size_t(0)
        result = self._dll.FD2GetVersionA(None, byref(size))
        if result == FPC_ERROR_TEMPLATE_SIZE:
            version = ctypes.create_string_buffer(size.value)
            result = self._dll.FD2GetVersionA(version, byref(size))
            if result == FPC_SUCCESS:
                return version.value.decode('utf-8')
        return "Unknown"
    
    def get_last_error(self):
        error = self._dll.FD2GetLastErrorMessageA()
        return error.decode('utf-8') if error else ""


class FaceRecognition:
    """Wrapper for DermalogFaceRecognition3 library"""
    
    def __init__(self):
        self._dll = None
        self._initialized = False
        self._load_library()
    
    def _load_library(self):
        dll_path = find_dll("DermalogFaceRecognition3.dll")
        if dll_path:
            try:
                dll_dir = os.path.dirname(dll_path)
                os.add_dll_directory(dll_dir)
                try:
                    self._dll = ctypes.WinDLL(dll_path)
                except Exception:
                    self._dll = ctypes.CDLL(dll_path)
            except OSError as e:
                raise DermalogSDKError(-1, f"Could not load DermalogFaceRecognition3.dll: {e}")
        else:
            raise DermalogSDKError(-1, "Could not find DermalogFaceRecognition3.dll")
        self._setup_functions()
    
    def _setup_functions(self):
        self._dll.FR3Initialize.argtypes = [c_char_p]
        self._dll.FR3Initialize.restype = c_long
        self._dll.FR3Uninitialize.argtypes = []
        self._dll.FR3Uninitialize.restype = c_long
        self._dll.FR3CreateFaceEncoderHandle.argtypes = [POINTER(c_void_p)]
        self._dll.FR3CreateFaceEncoderHandle.restype = c_long
        self._dll.FR3CreateFaceTemplateHandle.argtypes = [POINTER(c_void_p)]
        self._dll.FR3CreateFaceTemplateHandle.restype = c_long
        self._dll.FR3CreateFaceMatcherHandle.argtypes = [POINTER(c_void_p)]
        self._dll.FR3CreateFaceMatcherHandle.restype = c_long
        self._dll.FR3DestroyHandle.argtypes = [POINTER(c_void_p)]
        self._dll.FR3DestroyHandle.restype = c_long
        self._dll.FR3EncodeFace.argtypes = [c_void_p, c_void_p, POINTER(DDEKeyPoint), c_void_p]
        self._dll.FR3EncodeFace.restype = c_long
        self._dll.FR3VerifyTemplates.argtypes = [c_void_p, c_void_p, c_void_p, POINTER(c_float)]
        self._dll.FR3VerifyTemplates.restype = c_long
        self._dll.FR3SaveFaceTemplateToFile.argtypes = [c_void_p, c_char_p]
        self._dll.FR3SaveFaceTemplateToFile.restype = c_long
        self._dll.FR3LoadFaceTemplateFromFile.argtypes = [c_void_p, c_char_p]
        self._dll.FR3LoadFaceTemplateFromFile.restype = c_long
        self._dll.FR3GetFaceTemplateData.argtypes = [c_void_p, c_void_p, POINTER(c_size_t)]
        self._dll.FR3GetFaceTemplateData.restype = c_long
        self._dll.FR3LoadFaceTemplateFromMemory.argtypes = [c_void_p, c_void_p, c_size_t]
        self._dll.FR3LoadFaceTemplateFromMemory.restype = c_long
        self._dll.FR3GetVersionA.argtypes = [c_char_p, POINTER(c_size_t)]
        self._dll.FR3GetVersionA.restype = c_long
        self._dll.FR3GetLastErrorMessageA.argtypes = []
        self._dll.FR3GetLastErrorMessageA.restype = c_char_p
    
    def initialize(self):
        result = self._dll.FR3Initialize(None)
        if result != FPC_SUCCESS:
            raise DermalogSDKError(result, self.get_last_error())
        self._initialized = True
        return result
    
    def uninitialize(self):
        if self._initialized:
            self._dll.FR3Uninitialize()
            self._initialized = False
    
    def create_encoder(self):
        handle = c_void_p()
        result = self._dll.FR3CreateFaceEncoderHandle(byref(handle))
        if result != FPC_SUCCESS:
            raise DermalogSDKError(result, self.get_last_error())
        return handle
    
    def create_template(self):
        handle = c_void_p()
        result = self._dll.FR3CreateFaceTemplateHandle(byref(handle))
        if result != FPC_SUCCESS:
            raise DermalogSDKError(result, self.get_last_error())
        return handle
    
    def create_matcher(self):
        handle = c_void_p()
        result = self._dll.FR3CreateFaceMatcherHandle(byref(handle))
        if result != FPC_SUCCESS:
            raise DermalogSDKError(result, self.get_last_error())
        return handle
    
    def destroy_handle(self, handle):
        return self._dll.FR3DestroyHandle(byref(handle))
    
    def encode_face(self, encoder_handle, image_handle, keypoints, template_handle):
        kp_array = (DDEKeyPoint * len(keypoints))(*keypoints)
        result = self._dll.FR3EncodeFace(encoder_handle, image_handle, kp_array, template_handle)
        if result != FPC_SUCCESS:
            raise DermalogSDKError(result, self.get_last_error())
        return result
    
    def verify_templates(self, matcher_handle, template1, template2):
        score = c_float(0)
        result = self._dll.FR3VerifyTemplates(matcher_handle, template1, template2, byref(score))
        if result != FPC_SUCCESS:
            raise DermalogSDKError(result, self.get_last_error())
        return score.value
    
    def save_template(self, template_handle, filepath):
        result = self._dll.FR3SaveFaceTemplateToFile(template_handle, filepath.encode('utf-8'))
        if result != FPC_SUCCESS:
            raise DermalogSDKError(result, self.get_last_error())
        return result
    
    def load_template(self, template_handle, filepath):
        result = self._dll.FR3LoadFaceTemplateFromFile(template_handle, filepath.encode('utf-8'))
        if result != FPC_SUCCESS:
            raise DermalogSDKError(result, self.get_last_error())
        return result
    
    def get_template_data(self, template_handle):
        size = c_size_t(0)
        result = self._dll.FR3GetFaceTemplateData(template_handle, None, byref(size))
        if size.value > 0:
            data = (c_ubyte * size.value)()
            result = self._dll.FR3GetFaceTemplateData(template_handle, data, byref(size))
            if result == FPC_SUCCESS:
                return bytes(data)
        return None
    
    def load_template_from_memory(self, template_handle, data):
        data_array = (c_ubyte * len(data)).from_buffer_copy(data)
        result = self._dll.FR3LoadFaceTemplateFromMemory(template_handle, data_array, len(data))
        if result != FPC_SUCCESS:
            raise DermalogSDKError(result, self.get_last_error())
        return result
    
    def get_version(self):
        size = c_size_t(0)
        result = self._dll.FR3GetVersionA(None, byref(size))
        if result == FPC_ERROR_TEMPLATE_SIZE:
            version = ctypes.create_string_buffer(size.value)
            result = self._dll.FR3GetVersionA(version, byref(size))
            if result == FPC_SUCCESS:
                return version.value.decode('utf-8')
        return "Unknown"
    
    def get_last_error(self):
        error = self._dll.FR3GetLastErrorMessageA()
        return error.decode('utf-8') if error else ""


class FaceSDK:
    """High-level wrapper for complete face detection and recognition"""
    
    def __init__(self):
        self.image_exchange = None
        self.face_detection = None
        self.face_recognition = None
        self.detector_handle = None
        self.encoder_handle = None
        self.matcher_handle = None
        self._initialized = False
    
    def initialize(self):
        try:
            self.image_exchange = ImageExchange()
            self.image_exchange.initialize()
            print("[OK] ImageExchange initialized")
            
            self.face_detection = FaceDetection()
            self.face_detection.initialize()
            print("[OK] FaceDetection initialized")
            
            self.face_recognition = FaceRecognition()
            self.face_recognition.initialize()
            print("[OK] FaceRecognition initialized")
            
            self.detector_handle = self.face_detection.create_detector()
            self.encoder_handle = self.face_recognition.create_encoder()
            self.matcher_handle = self.face_recognition.create_matcher()
            
            self.face_detection.set_min_face_size(self.detector_handle, 0.1)
            
            self._initialized = True
            return True
        except DermalogSDKError as e:
            print(f"[ERROR] SDK Initialization Error: {e}")
            return False
    
    def uninitialize(self):
        if self.detector_handle:
            self.face_detection.destroy_handle(self.detector_handle)
        if self.encoder_handle:
            self.face_recognition.destroy_handle(self.encoder_handle)
        if self.matcher_handle:
            self.face_recognition.destroy_handle(self.matcher_handle)
        if self.face_recognition:
            self.face_recognition.uninitialize()
        if self.face_detection:
            self.face_detection.uninitialize()
        if self.image_exchange:
            self.image_exchange.uninitialize()
        self._initialized = False
        print("[OK] SDK uninitialized")
    
    def get_versions(self):
        return {
            "ImageExchange": self.image_exchange.get_version() if self.image_exchange else "N/A",
            "FaceDetection": self.face_detection.get_version() if self.face_detection else "N/A",
            "FaceRecognition": self.face_recognition.get_version() if self.face_recognition else "N/A"
        }
    
    def detect_faces_in_file(self, filepath):
        if not self._initialized:
            raise DermalogSDKError(-1, "SDK not initialized")
        image_handle = self.image_exchange.create_image()
        self.image_exchange.load_image_from_file(image_handle, filepath)
        try:
            num_faces = self.face_detection.find_faces(self.detector_handle, image_handle)
            if num_faces == 0:
                return []
            boxes = self.face_detection.get_faces(self.detector_handle, num_faces)
            faces = []
            for box in boxes:
                num_kp = self.face_detection.find_keypoints(self.detector_handle, image_handle, box)
                keypoints = self.face_detection.get_keypoints(self.detector_handle, num_kp)
                pose = self.face_detection.find_pose(self.detector_handle, image_handle, keypoints, 1)
                quality = self.face_detection.check_face_quality(self.detector_handle, image_handle, keypoints)
                faces.append({
                    "bounding_box": {"x": box.x, "y": box.y, "width": box.width, "height": box.height, "confidence": box.confidence},
                    "keypoints": [(kp.x, kp.y) for kp in keypoints],
                    "pose": {"roll": pose.roll, "pitch": pose.pitch, "yaw": pose.yaw},
                    "quality": quality,
                    "_keypoints_raw": keypoints
                })
            return faces
        finally:
            self.image_exchange.destroy_handle(image_handle)
    
    def create_face_template_from_file(self, filepath):
        if not self._initialized:
            raise DermalogSDKError(-1, "SDK not initialized")
        image_handle = self.image_exchange.create_image()
        self.image_exchange.load_image_from_file(image_handle, filepath)
        try:
            num_faces = self.face_detection.find_faces(self.detector_handle, image_handle)
            if num_faces == 0:
                return None
            boxes = self.face_detection.get_faces(self.detector_handle, 1)
            box = boxes[0]
            num_kp = self.face_detection.find_keypoints(self.detector_handle, image_handle, box)
            keypoints = self.face_detection.get_keypoints(self.detector_handle, num_kp)
            template_handle = self.face_recognition.create_template()
            self.face_recognition.encode_face(self.encoder_handle, image_handle, keypoints, template_handle)
            template_data = self.face_recognition.get_template_data(template_handle)
            self.face_recognition.destroy_handle(template_handle)
            return template_data
        finally:
            self.image_exchange.destroy_handle(image_handle)
    
    def compare_faces(self, template1_data, template2_data):
        if not self._initialized:
            raise DermalogSDKError(-1, "SDK not initialized")
        template1 = self.face_recognition.create_template()
        template2 = self.face_recognition.create_template()
        try:
            self.face_recognition.load_template_from_memory(template1, template1_data)
            self.face_recognition.load_template_from_memory(template2, template2_data)
            score = self.face_recognition.verify_templates(self.matcher_handle, template1, template2)
            return score
        finally:
            self.face_recognition.destroy_handle(template1)
            self.face_recognition.destroy_handle(template2)
    
    def compare_files(self, filepath1, filepath2):
        template1 = self.create_face_template_from_file(filepath1)
        template2 = self.create_face_template_from_file(filepath2)
        if template1 is None:
            raise DermalogSDKError(-1, f"No face found in {filepath1}")
        if template2 is None:
            raise DermalogSDKError(-1, f"No face found in {filepath2}")
        return self.compare_faces(template1, template2)


_sdk_instance = None

def get_sdk():
    global _sdk_instance
    if _sdk_instance is None:
        _sdk_instance = FaceSDK()
    return _sdk_instance
