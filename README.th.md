# GitHub Markdown Studio

[English](README.md) · **ไทย** · [简体中文](README.zh-CN.md)

ใช้ GitHub Markdown Studio เขียนคู่มือ ตรวจ README หรือปรับคำแปลเมื่อเอกสารต้นฉบับเปลี่ยน สกิลช่วยเลือกตัวอย่างและแผนภาพที่ทำให้ผู้อ่านรู้ว่าจะลงมือทำอะไรต่อ

![ตัวอย่าง Markdown ทางซ้ายแสดงผลเป็นหัวข้อ รายการ และลิงก์ทางขวา](examples/assets/markdown-preview.th.svg)

> [!IMPORTANT]
> **โครงการนี้ยังอยู่ระหว่างการพัฒนา ไม่ใช่ผลรับรองการทำงานกับทุก agent หรือผลยืนยันว่าเหนือกว่าสกิลอื่น** มีคำสั่งสำหรับ agent และเครื่องมือออฟไลน์ที่ผ่านชุดทดสอบ การสร้างภาพประกอบด้วย AI ต้องใช้เครื่องมือสร้างภาพของ agent ส่วนตัวสร้าง SVG ที่ให้มาเป็นการวาดแบบกำหนดโครงสร้าง ไม่ใช่ภาพจากโมเดล AI

## ติดตั้ง

[วิธีติดตั้งสำหรับแต่ละ agent และวิธีใช้กับไคลเอนต์ API (ภาษาอังกฤษ)](docs/PORTABILITY.md)

ติดตั้งสกิลจาก GitHub ด้วยคำสั่งนี้

```bash
npx skills add whale-devx/github-markdown-studio-skills --skill github-markdown-studio
```

สำหรับ checkout ที่กำลังพัฒนา ให้ติดตั้งจากโฟลเดอร์ repository ในเครื่องแทน:

```bash
npx skills add . --skill github-markdown-studio
```

เพิ่ม `-g` เพื่อติดตั้งระดับผู้ใช้ หรือ `-a <agent-id>` เพื่อเลือก agent ที่ CLI รองรับ เอกสาร Skills CLI ปัจจุบันระบุ Node.js 22.20 ขึ้นไป ดูรายละเอียดใน [คู่มือติดตั้ง](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) การติดตั้งเพิ่มชุดคำสั่งให้ agent แต่ไม่ได้เพิ่มเครื่องมือสร้างภาพหรือสิทธิ์เข้าถึงเบราว์เซอร์ให้โดยอัตโนมัติ

**ลองใช้หลังติดตั้ง** เปิดโฟลเดอร์รีโปนี้ใน agent แล้วลองถามว่า

> ใช้ github-markdown-studio โหมด audit อ่าน README.th.md แล้วชี้ว่าคนที่เพิ่งมาช่วยพัฒนาอาจติดตรงไหนตอนติดตั้ง

## ใช้งานข้าม agent และผู้ให้บริการโมเดล

สกิลนี้ออกแบบให้ **ไม่ผูกกับ provider** โดยใช้ `SKILL.md` มาตรฐานชุดเดียว ไม่ต้องมี API, SDK, token หรือเครื่องมือเฉพาะค่าย และไม่แยกสกิลตามชื่อโมเดล สามารถติดตั้งด้วยตัวโหลด Agent Skills ที่รองรับ โดย Skills CLI มีรายชื่อ Claude Code, Codex, Gemini CLI, Cursor, GitHub Copilot, OpenCode, Windsurf, Cline, Roo Code และอื่น ๆ **การที่ CLI รองรับการติดตั้งไม่ได้หมายความว่าโครงการนี้ทดสอบการทำงานครบแล้วทุก agent** อ่าน [หลักเกณฑ์การทำงานข้ามผู้ให้บริการ](skills/github-markdown-studio/references/agent-portability.md)

เลือกวิธีทำงานจาก **เครื่องมือที่ host มีให้จริง** ไม่ใช่ชื่อโมเดล Python เครื่องมือสร้าง/แก้ภาพ อินเทอร์เน็ต และเบราว์เซอร์ล้วนเป็นส่วนเสริม ถ้าขอภาพจาก AI แต่ไม่มีเครื่องมือสร้างภาพ ต้องรายงานว่า `blocked` ห้ามนำ SVG หรือ prompt มาอ้างว่าเป็นภาพที่ AI สร้างแล้ว ส่วนคำแปลทุกภาษาต้องผ่านการทบทวนคุณภาพภาษาด้วย

เครื่องมือตรวจความสามารถแบบออฟไลน์อ่านไฟล์ที่ผู้ใช้หรือ host กำหนด แล้วเสนอวิธีทำงานโดยไม่ตรวจหา agent และไม่รันงานจริง:

```bash
python skills/github-markdown-studio/scripts/capability_plan.py --input examples/host-capabilities.json
```

ผลลัพธ์บอกว่าวิธีใดมีความสามารถเบื้องต้นเพียงพอ ไม่ใช่ว่าทำงานสำเร็จแล้ว การติดตั้งและเรียกใช้ใน agent แต่ละตัวต้องทดสอบแยกกัน

## ระบุผลลัพธ์ที่ต้องการ

```text
ใช้ github-markdown-studio ปรับเอกสารใน docs/ สำหรับผู้ร่วมพัฒนาใหม่
รักษาข้อเท็จจริงที่มีหลักฐานและภาพลักษณ์เดิมของโปรเจกต์
รองรับธีม Light/Dark และจัดทำฉบับภาษาอังกฤษกับภาษาไทย
ใช้แผนภาพหรือภาพประกอบที่สร้างขึ้นเฉพาะเมื่อช่วยให้เข้าใจง่ายขึ้น
รายงานสิ่งที่ตรวจแล้วและสิ่งที่ยังยืนยันไม่ได้
ไม่แก้โค้ดแอปพลิเคชันหรือการตั้งค่า repository
```

ใช้โหมด `audit` เมื่อต้องการตรวจโดยไม่แก้ไฟล์ ส่วนโหมดอื่นคือ `create`, `improve` และ `sync` ระบุขอบเขตเป็นไฟล์ โฟลเดอร์ หรือทั้ง repository อย่างชัดเจน

## สิ่งที่มีในรุ่นนี้

| ความสามารถ | การทำงานในรุ่นนี้ |
| --- | --- |
| ไม่จำกัด README | คำแนะนำตามประเภทเอกสาร ทั้งคู่มือ เอกสารอ้างอิง สถาปัตยกรรม คู่มือดูแลระบบ บันทึกการเปลี่ยนแปลง และไฟล์สำหรับ agent |
| Light และ Dark | ใช้รูปแบบที่ GitHub รองรับ มีแนวทางภาพคู่ธีมและตัวสร้าง SVG สองธีมแบบออฟไลน์ |
| หลายภาษา | ขั้นตอนแปล อภิธานศัพท์ ลิงก์เลือกภาษา และการตรวจคำแปลที่ต้องทบทวน พร้อมตัวอย่างอังกฤษ–ไทย |
| ภาพช่วยอธิบาย | แนวทาง Mermaid ตัวสร้าง SVG และขั้นตอนใช้เครื่องมือสร้างภาพของ agent เมื่อมี |
| การตรวจสอบ | ตรวจในเครื่องแบบอ่านอย่างเดียว ระบุสิ่งที่ยังไม่ได้ทดสอบ และมีชุดทดสอบป้องกันข้อผิดพลาดซ้ำ |
| การแก้ไขอย่างจำกัด | รักษาขอบเขต frontmatter และหลักฐาน ไม่เผยแพร่การแก้ไขเองโดยพลการ |
| ใช้งานข้าม agent | ใช้มาตรฐาน Agent Skills และเครื่องมือตรวจ capability โดยไม่ต้องใช้ SDK ของโมเดลใด |

ภาษาอื่นใช้ขั้นตอนเดียวกันได้ แต่ยังไม่ได้ตรวจคุณภาพภาษาและการแสดงผลครบทุกภาษา เครื่องมือที่ให้มาไม่แปลข้อความอัตโนมัติ ไม่รันคำสั่งเริ่มใช้งาน ไม่เรนเดอร์ Mermaid และไม่รับรองผลการแสดงบน GitHub จริง หากต้องการตรวจลิงก์ภายนอก ให้ดูรายการ URL แบบออฟไลน์ก่อน แล้วเลือกหน้าที่ต้องการตรวจผ่าน HTTPS โดยไม่ส่งข้อมูลเข้าสู่ระบบ [วิธีตรวจลิงก์ภายนอก](skills/github-markdown-studio/references/verification.md#check-selected-external-pages)

## รูปแบบขั้นสูง ไม่จำกัดเฉพาะ README

มีคู่มืออ้างอิงจากต้นทาง ตัวอย่างอังกฤษ–ไทย และขอบเขตการตรวจสำหรับทั้งสิบหัวข้อในหมวด advanced formatting ของ GitHub ได้แก่ ตาราง ส่วนพับได้ บล็อกโค้ด แผนภาพ คณิตศาสตร์ autolinks ไฟล์แนบ รายการงาน ลิงก์โค้ดถาวร และคำสำคัญที่มีผลต่อ workflow โดยแผนภาพครอบคลุม **Mermaid, GeoJSON, TopoJSON และ ASCII STL** ไม่ใช่เฉพาะ Mermaid

ตัวตรวจแยกไฟล์ repository ออกจากข้อความบทสนทนาและ workflow ด้วย `--surface` และ `--pr-target` ตรวจโครงสร้างเฉพาะที่ระบุไว้ ไม่ใช่การตรวจทุก grammar หรือการแสดงผลจริง ส่วนเพิ่มเติมนี้ไม่ต้องใช้ SDK ของ provider ไม่แยกสกิลตามโมเดล ไม่เรียกบริการสร้างภาพ และไม่เพิ่มแพ็กเกจใหม่

[คู่มือรูปแบบ](skills/github-markdown-studio/references/advanced-formatting.md) · [ตัวอย่างอังกฤษ](examples/advanced-formatting.en.md) · [ตัวอย่างไทย](examples/advanced-formatting.th.md) · [หัวข้อและข้อจำกัด](skills/github-markdown-studio/assets/formatting-coverage.json)

## ขั้นตอนการทำงาน

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="examples/assets/workflow.th.dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="examples/assets/workflow.th.light.svg">
  <img src="examples/assets/workflow.th.light.svg" alt="สี่ขั้นตอน: อ่านข้อมูลต้นทาง เลือกภาพช่วยอธิบาย ปรับธีมและภาษา แล้วตรวจสอบพร้อมรายงานผล" width="640">
</picture>

ทั้งสองธีมใช้ขั้นตอนและตำแหน่งองค์ประกอบเดียวกัน ภาพนี้สร้างจาก [JSON หลายภาษา](examples/workflow.json) ไม่ใช่โมเดลสร้างภาพ ดูเพิ่มเติมใน [ตัวอย่างภาพและแผนภาพ](examples/README.md)

## เครื่องมือออฟไลน์

ใช้คำสั่งของสกิลได้โดยไม่ต้องมี Python ส่วนเครื่องมือเสริมต้องใช้ Python 3.10 ขึ้นไป และเฉพาะตัวตรวจเอกสารที่ต้องติดตั้งแพ็กเกจเพิ่ม รันจาก checkout:

```bash
python -m pip install -r skills/github-markdown-studio/scripts/requirements.txt
python skills/github-markdown-studio/scripts/audit.py . --translations i18n-manifest.json --strict
python -m unittest discover -s tests -v
```

สร้างภาพสองธีมสำหรับทุกภาษาที่ระบุในไฟล์แผนภาพ:

```bash
python skills/github-markdown-studio/scripts/render_diagram.py examples/workflow.json --output /tmp/studio-assets
```

ไฟล์ผลลัพธ์เดิมจะไม่ถูกเขียนทับ เว้นแต่ระบุ `--force` อ่านวิธีอ้างอิงสกิลที่ติดตั้ง การรายงาน JSON และข้อจำกัดใน [คู่มือใช้งาน](docs/usage.md)

## เอกสารที่เกี่ยวข้อง

[คำสั่งของสกิล](skills/github-markdown-studio/SKILL.md) · [วิธีใช้งาน](docs/usage.md) · [สถาปัตยกรรม](docs/architecture.md) · [ผลตรวจสอบ](docs/validation.md) · [แผนพัฒนา](docs/roadmap.md) · [ร่วมพัฒนา](CONTRIBUTING.md)

## ใบอนุญาต

[MIT](LICENSE) เมื่อสกิลแก้เอกสารของ repository อื่น ต้องรักษาอัตลักษณ์และข้อกำหนดใบอนุญาตเดิมของโปรเจกต์นั้นด้วย
