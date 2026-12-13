# Goobies ภาษาไทย (mod แปลไทย)

mod แปลไทยเกม [Goobies](https://store.steampowered.com/app/2294130/) บน Steam ทำให้เกมเป็นภาษาไทยทั้งเกม พร้อมฟอนต์ไทยและตัวติดตั้งคลิกเดียว | Thai translation mod for Goobies

หน้าเว็บ: https://tonnum004.github.io/GoobiesThai/ · ดาวน์โหลด: [Releases](https://github.com/tonnum004/GoobiesThai/releases/latest)

- แปลครบทุกข้อความในเกม (872 ข้อความ): เมนู ตั้งค่า ไอเทม อัปเกรด อาร์ทิแฟกต์ ความสำเร็จ และสารานุกรม
- ชื่อตัวละครและมอนสเตอร์ (Zigrid, Mumsa, Dizzy Wizzy ฯลฯ) คงเป็นภาษาอังกฤษ
- ใส่ตัวอักษรไทยลงในฟอนต์ของเกม (ARCO + ตัวไทยจาก Mitr Bold)

## ติดตั้ง

1. ไปที่หน้า [Releases](../../releases) แล้วโหลด `GoobiesThai-vX.Y.Z.zip`
2. แตก zip ออกมา (คลิกขวา > Extract All)
3. ดับเบิลคลิก `Install.bat`
   - ถ้า Windows ขึ้น "Windows protected your PC" ให้กด **More info** แล้ว **Run anyway**
4. เปิดเกม ในเมนูตั้งค่าเลือกภาษา **English** ไว้ (mod แทนที่ภาษาอังกฤษด้วยภาษาไทย)

ตัวติดตั้งจะหาเกมใน Steam เอง และใส่ mod ให้ทั้ง DX11 และ Vulkan

อัปเดตเวอร์ชันใหม่: โหลด zip ใหม่แล้วกด `Install.bat` อีกครั้ง

ถ้าเกมอัปเดตแล้วข้อความเพี้ยนหรือเกมเปิดไม่ขึ้น ให้กด `Uninstall.bat` ก่อน แล้วรอเวอร์ชันใหม่ของ mod

## ถอนการติดตั้ง

ดับเบิลคลิก `Uninstall.bat` จะลบไฟล์ `zzz_GoobiesThai_P.pak` ออกจากเกม

## ช่วยแปล

คำแปลอยู่ใน [`thai.csv`](thai.csv) คอลัมน์ `key,source,Translation` แก้คอลัมน์ `Translation` แล้วส่ง PR มาได้ แถวที่ `Translation` ว่างจะแสดงภาษาอังกฤษ

ห้ามแก้หรือลบสิ่งเหล่านี้ในคำแปล (ต้องมีครบเหมือนต้นฉบับ):

- แท็กสี `<Green>...</>`, `<Grey>...</>`, `<Red>...</>`, `<Yellow>...</>`, `<Blue>...</>`
- ตัวแปร `{dmg}`, `{1}`, `{old}` ฯลฯ
- ตัวเลขที่เกมคำนวณ `|6|` และ `[0.25]`
- การขึ้นบรรทัดใหม่

`make_mod.py` จะเตือนถ้าแท็กหรือตัวแปรในคำแปลไม่ตรงกับต้นฉบับ

## Build

ต้องมี Python + `pip install fonttools` และไฟล์ `Game_en_original.locres` (ไฟล์ `Shooter/Content/Localization/Game/en/Game.locres` ของเกม export ด้วย [FModel](https://fmodel.app) ตั้ง UE 5.1) วางไว้ในโฟลเดอร์นี้ ไฟล์นี้เป็นของเกม ห้าม commit

```powershell
.\release.ps1                  # ได้ dist\GoobiesThai-v1.0.0.zip
.\release.ps1 -Version 1.0.1
```

- `make_thai_font.py` รวมตัวไทยจาก `fonts/Mitr-Bold.ttf` เข้ากับ `fonts/ARCO_for_OSX_original.ttf` (ยกวรรณยุกต์ให้อยู่เหนือสระบน)
- `make_mod.py` สร้าง `Game.locres` จาก `thai.csv` แล้วแพ็กกับฟอนต์เป็น `mod/zzz_GoobiesThai_P.pak` (pak v11 ไม่บีบอัด)

## สัญญาอนุญาต

ฟอนต์ ARCO (Rafael Olivo Díaz, Denis Ignatov) และ Mitr (Cadson Demak) ใช้ SIL Open Font License ดู [`OFL.txt`](OFL.txt)

---
mod นี้ทำโดยแฟนเกม ไม่เกี่ยวข้องกับผู้พัฒนา Goobies
