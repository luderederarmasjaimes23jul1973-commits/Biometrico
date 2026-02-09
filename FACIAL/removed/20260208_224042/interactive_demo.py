"""
DERMALOG Face Recognition - Interactive Demo Script
Script interactivo para demostrar las funcionalidades
"""

import os
import sys
from pathlib import Path
from application import FacialRecognitionApp


def clear_screen():
    """Limpia la pantalla"""
    os.system('cls' if os.name == 'nt' else 'clear')


def print_menu():
    """Imprime el menú principal"""
    print("\n" + "=" * 60)
    print("  DERMALOG Face Recognition - Menú Interactivo")
    print("=" * 60)
    print("\n1. Registrar nuevo rostro")
    print("2. Reconocer rostro en imagen")
    print("3. Detectar rostros en imagen")
    print("4. Listar rostros registrados")
    print("5. Eliminar rostro registrado")
    print("6. Ver estadísticas")
    print("7. Salir")
    print("\n" + "-" * 60)


def get_valid_file(prompt: str) -> str:
    """Obtiene una ruta de archivo válida"""
    while True:
        file_path = input(prompt).strip('"\'')
        if Path(file_path).exists():
            return file_path
        print(f"❌ Archivo no encontrado: {file_path}")


def menu_register(app: FacialRecognitionApp):
    """Menú para registrar rostro"""
    print("\n--- REGISTRAR NUEVO ROSTRO ---")
    name = input("Nombre de la persona: ").strip()
    
    if not name:
        print("❌ El nombre no puede estar vacío")
        return
    
    image_path = get_valid_file("Ruta a la imagen: ")
    
    if app.register_face(name, image_path):
        print(f"✅ Rostro registrado exitosamente: {name}")
    else:
        print(f"❌ Error al registrar rostro")


def menu_recognize(app: FacialRecognitionApp):
    """Menú para reconocer rostro"""
    print("\n--- RECONOCER ROSTRO ---")
    image_path = get_valid_file("Ruta a la imagen: ")
    
    result = app.recognize_face(image_path)
    
    if result["success"]:
        if result["match"]:
            print(f"\n✅ COINCIDENCIA ENCONTRADA")
            print(f"   Nombre: {result['name']}")
            print(f"   Puntuación: {result['score']:.2f}%")
        else:
            print(f"\n⚠️  Sin coincidencia exacta")
            print(f"   Mejor puntuación: {result['score']:.2f}%")
            
            if result["all_scores"]:
                print("\n   Puntuaciones de comparación:")
                for name, score in sorted(result["all_scores"].items(), 
                                         key=lambda x: x[1], reverse=True):
                    percentage = min(100, int(score))
                    bar = "█" * (percentage // 5) + "░" * (20 - percentage // 5)
                    print(f"     {name:<20} [{bar}] {score:.2f}%")
    else:
        print(f"\n❌ Error: {result.get('error', 'Error desconocido')}")


def menu_detect(app: FacialRecognitionApp):
    """Menú para detectar rostros"""
    print("\n--- DETECTAR ROSTROS ---")
    image_path = get_valid_file("Ruta a la imagen: ")
    
    faces = app.detect_faces(image_path)
    
    if faces:
        print(f"\n✅ Se detectaron {len(faces)} rostro(s)")
        
        for i, face in enumerate(faces, 1):
            print(f"\nRostro {i}:")
            print(f"  Posición: X={face['x']:.0f}, Y={face['y']:.0f}")
            print(f"  Tamaño: {face['width']:.0f}x{face['height']:.0f} píxeles")
            print(f"  Confianza: {face['confidence']:.1%}")
            
            if 'pose' in face:
                pose = face['pose']
                print(f"  Orientación (Pose):")
                print(f"    Roll:  {pose['roll']:.1f}°")
                print(f"    Pitch: {pose['pitch']:.1f}°")
                print(f"    Yaw:   {pose['yaw']:.1f}°")
            
            if 'quality' in face:
                print(f"  Calidad: {face['quality']:.2%}")
    else:
        print("\n⚠️  No se detectaron rostros en la imagen")


def menu_list(app: FacialRecognitionApp):
    """Menú para listar rostros"""
    print("\n--- ROSTROS REGISTRADOS ---")
    
    faces = app.list_registered_faces()
    
    if not faces:
        print("La base de datos está vacía")
    else:
        print(f"\nTotal: {len(faces)} rostro(s)")


def menu_delete(app: FacialRecognitionApp):
    """Menú para eliminar rostro"""
    print("\n--- ELIMINAR ROSTRO ---")
    
    faces = app.list_registered_faces()
    
    if not faces:
        print("No hay rostros para eliminar")
        return
    
    name = input("Nombre a eliminar: ").strip()
    
    if name in faces:
        confirm = input(f"¿Confirma eliminar a {name}? (s/n): ").lower()
        if confirm == 's':
            if app.delete_face(name):
                print(f"✅ Rostro eliminado: {name}")
            else:
                print(f"❌ Error al eliminar")
        else:
            print("Cancelado")
    else:
        print(f"❌ Rostro no encontrado: {name}")


def menu_statistics(app: FacialRecognitionApp):
    """Menú para ver estadísticas"""
    print("\n--- ESTADÍSTICAS ---")
    app.show_statistics()


def main():
    """Función principal"""
    
    # Encabezado
    print("\n" + "=" * 60)
    print("  DERMALOG Face Recognition System")
    print("  Aplicación de Reconocimiento Facial")
    print("=" * 60)
    print("\nInitializando sistema...")
    
    try:
        # Inicializar aplicación
        app = FacialRecognitionApp()
        print("✅ Sistema listo")
        
        # Menú interactivo
        while True:
            print_menu()
            choice = input("Seleccione una opción (1-7): ").strip()
            
            if choice == '1':
                menu_register(app)
            elif choice == '2':
                menu_recognize(app)
            elif choice == '3':
                menu_detect(app)
            elif choice == '4':
                menu_list(app)
            elif choice == '5':
                menu_delete(app)
            elif choice == '6':
                menu_statistics(app)
            elif choice == '7':
                print("\n" + "=" * 60)
                print("¡Gracias por usar DERMALOG Face Recognition!")
                print("=" * 60 + "\n")
                break
            else:
                print("❌ Opción inválida. Intente nuevamente.")
            
            input("\nPresione Enter para continuar...")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Aplicación interrumpida por el usuario")
    except Exception as e:
        print(f"\n❌ Error: {e}")
    finally:
        print("Cerrando aplicación...")
        if 'app' in locals():
            app.cleanup()


if __name__ == '__main__':
    main()
