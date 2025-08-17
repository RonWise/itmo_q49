#!/usr/bin/env python3
"""
Скрипт для проверки статуса данных о программах
"""

import json
import os
import sys
from datetime import datetime

def check_data_status():
    """Проверка статуса данных о программах"""
    data_file = 'data/programs_data.json'
    
    try:
        if not os.path.exists(data_file):
            print("❌ Файл данных не найден")
            return False
        
        with open(data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        programs = {k: v for k, v in data.items() if k != 'metadata'}
        metadata = data.get('metadata', {})
        
        print("📊 Статус данных:")
        print(f"   Программ: {len(programs)}")
        print(f"   Дисциплин: {sum(len(prog.get('subjects', [])) for prog in programs.values())}")
        print(f"   Карьерных позиций: {sum(len(prog.get('career_prospects', [])) for prog in programs.values())}")
        
        if 'parsed_at' in metadata:
            parsed_at = datetime.fromisoformat(metadata['parsed_at'])
            age = datetime.now() - parsed_at
            print(f"   Возраст данных: {age.days} дней, {age.seconds // 3600} часов")
            
            if age.total_seconds() < 24 * 3600:
                print("   ✅ Данные актуальны")
            else:
                print("   ⚠️  Данные устарели")
        else:
            print("   ❌ Метаданные не найдены")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Ошибка: {e}")
        return False

if __name__ == "__main__":
    success = check_data_status()
    sys.exit(0 if success else 1)
