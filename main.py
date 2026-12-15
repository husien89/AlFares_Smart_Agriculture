import flet as ft

def main(page: ft.Page):
    page.title = "AlFares Smart Agri"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#F1F8E9"
    page.window_width = 400
    page.window_height = 800

    page.add(
        ft.Column([
            ft.Text("🌾 الفارس الذكي", size=32, weight="bold", color="#2E7D32"),
            ft.Text("إدارة مزرعتك بذكاء عالمي", size=16, color="grey"),
            ft.ElevatedButton("فحص التربة", icon="layers", bgcolor="#2E7D32", color="white", width=300, height=50),
            ft.ElevatedButton("الطقس والمخاطر", icon="cloud", bgcolor="white", color="#2E7D32", width=300, height=50),
            ft.ElevatedButton("الأسمدة والإنتاج", icon="eco", bgcolor="white", color="#2E7D32", width=300, height=50),
            ft.ElevatedButton("مسح QR / تشخيص بالكاميرا", icon="qr_code_scanner", bgcolor="#FF9800", color="white", width=300, height=50),
        ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
    )

ft.app(target=main)
