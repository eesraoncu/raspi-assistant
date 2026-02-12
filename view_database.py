#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sqlite3
import os
from datetime import datetime

DB_PATH = "/home/pi/raspi_assistant/database/assistant.db"

def print_separator(char="=", length=80):
    print(char * length)

def view_system_logs(cursor, limit=20):
    print_separator()
    print(f"?? SİSTEM LOGLARI (Son {limit} kayıt)")
    print_separator()
    
    cursor.execute(
        "SELECT * FROM system_logs ORDER BY id DESC LIMIT ?", (limit,)
    )
    rows = cursor.fetchall()
    
    if not rows:
        print("? Henüz log kaydı yok.")
        return
    
    print(f"{'ID':<6} {'TARİH-SAAT':<20} {'EVENT TYPE':<20} {'MESAJ':<30}")
    print("-" * 80)
    
    for row in rows:
        row_id = row[0]
        timestamp = row[1]
        event_type = row[2]
        message = row[3] if row[3] else ""
        
        # Tarihi daha okunabilir yap
        try:
            dt = datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
            date_str = dt.strftime("%d.%m.%Y %H:%M:%S")
        except:
            date_str = timestamp
        
        print(f"{row_id:<6} {date_str:<20} {event_type:<20} {message[:30]:<30}")
    
    print()

def view_sensor_data(cursor, limit=20):
    print_separator()
    print(f"???  SENSÖR VERİLERİ (Son {limit} kayıt)")
    print_separator()
    
    cursor.execute(
        "SELECT * FROM sensor_data ORDER BY id DESC LIMIT ?", (limit,)
    )
    rows = cursor.fetchall()
    
    if not rows:
        print("Henüz sensör verisi yok.")
        return
    
    print(f"{'ID':<6} {'TARİH-SAAT':<20} {'SENSÖR TİPİ':<20} {'DEĞER':<15}")
    print("-" * 80)
    
    for row in rows:
        row_id = row[0]
        timestamp = row[1]
        sensor_type = row[2]
        value = row[3]
        
        # Tarihi daha okunabilir yap
        try:
            dt = datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
            date_str = dt.strftime("%d.%m.%Y %H:%M:%S")
        except:
            date_str = timestamp
        
        print(f"{row_id:<6} {date_str:<20} {sensor_type:<20} {value:<15.2f}")
    
    print()

def view_system_settings(cursor):
    print_separator()
    print("??  SİSTEM AYARLARI")
    print_separator()
    
    cursor.execute("SELECT * FROM system_settings ORDER BY key")
    rows = cursor.fetchall()
    
    if not rows:
        print("Henüz ayar kaydı yok.")
        return
    
    print(f"{'KEY':<30} {'VALUE':<30}")
    print("-" * 80)
    
    for row in rows:
        key = row[0]
        value = row[1]
        print(f"{key:<30} {value:<30}")
    
    print()

def show_statistics(cursor):
    print_separator()
    print("VERİTABANI İSTATİSTİKLERİ")
    print_separator()
    
    cursor.execute("SELECT COUNT(*) FROM system_logs")
    log_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM sensor_data")
    sensor_count = cursor.fetchone()[0]
    
    cursor.execute("""
        SELECT event_type, COUNT(*) as count 
        FROM system_logs 
        GROUP BY event_type 
        ORDER BY count DESC
    """)
    event_types = cursor.fetchall()
    
    cursor.execute("""
        SELECT sensor_type, COUNT(*) as count, 
               MIN(value) as min_val, 
               MAX(value) as max_val,
               AVG(value) as avg_val
        FROM sensor_data 
        GROUP BY sensor_type
    """)
    sensor_types = cursor.fetchall()
    
    print(f"Toplam Log Sayısı: {log_count}")
    print(f"Toplam Sensör Verisi: {sensor_count}")
    print()
    
    if event_types:
        print("Event Type Dağılımı:")
        for et in event_types:
            print(f"  - {et[0]}: {et[1]} adet")
        print()
    
    if sensor_types:
        print("Sensör Verisi Özeti:")
        for st in sensor_types:
            print(f"  - {st[0]}: {st[1]} adet | Min: {st[2]:.2f} | Max: {st[3]:.2f} | Ortalama: {st[4]:.2f}")
        print()

def interactive_query(cursor):
    print_separator()
    print("ÖZEL SQL SORGUSU")
    print_separator()
    print("SQL sorgunuzu girin (Çıkmak için 'q' veya boş bırakın):")
    
    query = input("SQL> ").strip()
    
    if not query or query.lower() == 'q':
        return False
    
    try:
        cursor.execute(query)
        rows = cursor.fetchall()
        
        if rows:
            col_names = [description[0] for description in cursor.description]
            
            header = " | ".join(f"{col:<20}" for col in col_names)
            print(header)
            print("-" * len(header))
            
            for row in rows:
                row_str = " | ".join(f"{str(val):<20}" for val in row)
                print(row_str)
            
            print(f"\n? {len(rows)} satır bulundu.\n")
        else:
            print("Sorgu başarıyla çalıştırıldı. (Sonuç yok)\n")
    
    except Exception as e:
        print(f"? Hata: {e}\n")
    
    return True
def main():
    if not os.path.exists(DB_PATH):
        print(f"Veritabanı bulunamadı: {DB_PATH}")
        print("Lütfen doğru yolda olduğunuzdan emin olun.")
        return
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("\n" + "="*80)
    print("RASPBERRY PI ASSISTANT VERİTABANI GÖRÜNTÜLEYİCİ ??")
    print("="*80 + "\n")
    
    while True:
        print("Ne yapmak istiyorsunuz?")
        print("  1) Sistem loglarını görüntüle")
        print("  2) Sensör verilerini görüntüle")
        print("  3) Sistem ayarlarını görüntüle")
        print("  4) İstatistikleri görüntüle")
        print("  5) Hepsini görüntüle")
        print("  6) Özel SQL sorgusu çalıştır")
        print("  0) Çıkış")
        print()
        
        choice = input("Seçiminiz (0-6): ").strip()
        print()
        
        if choice == "1":
            limit = input("Kaç kayıt gösterilsin? (varsayılan: 20): ").strip()
            limit = int(limit) if limit.isdigit() else 20
            view_system_logs(cursor, limit)
        
        elif choice == "2":
            limit = input("Kaç kayıt gösterilsin? (varsayılan: 20): ").strip()
            limit = int(limit) if limit.isdigit() else 20
            view_sensor_data(cursor, limit)
        
        elif choice == "3":
            view_system_settings(cursor)
        
        elif choice == "4":
            show_statistics(cursor)
        
        elif choice == "5":
            view_system_settings(cursor)
            show_statistics(cursor)
            view_system_logs(cursor, 20)
            view_sensor_data(cursor, 20)
        
        elif choice == "6":
            while interactive_query(cursor):
                pass
        
        elif choice == "0":
            print("Görüşmek Üzere!")
            break
        
        else:
            print("Geçersiz seçim. Lütfen 0-6 arası bir sayı girin.\n")
    
    conn.close()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n?? Programdan çıkılıyor...")
    except Exception as e:
        print(f"\n? Beklenmeyen hata: {e}")

