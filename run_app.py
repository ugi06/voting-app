import os
import sys
import subprocess

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def run_motor():
    print("🚀 Örüntü Motoru Başlatılıyor...")
    sys.path.insert(0, BASE_DIR)
    from ui.motor_gui import MotorGUI
    app = MotorGUI()
    app.show()

def run_streamlit(app_name):
   
    file_path = os.path.join(BASE_DIR, "ui", f"{app_name}.py")
    if os.path.exists(file_path):
        print(f"🚀 {app_name} Başlatılıyor...")
        
        env = os.environ.copy()
        env["PYTHONPATH"] = BASE_DIR
        
        try:
            subprocess.run(["streamlit", "run", file_path], env=env)
        except KeyboardInterrupt:
            print("\nUygulama kapatıldı.")
    else:
        print(f"❌ Hata: {file_path} bulunamadı!")

if __name__ == "__main__":
    print("\n--- Görsel YÖNETİM SİSTEMİ ---")
    print("1: Tasarım Motoru (Matplotlib)")
    print("2: Karşılaştırma Ekranı (Streamlit)")
    print("3: Admin Paneli (Streamlit)")
    
    choice = input("\nSeçiminiz: ")
    
    if choice == "1":
        run_motor()
    elif choice == "2":
        run_streamlit("streamlit_app")
    elif choice == "3":
        run_streamlit("admin_panel")
    else:
        print("Geçersiz seçim.")