# **คู่มือการเขียน Prompt และเทคนิคการใช้งาน Google Flow ฉบับสมบูรณ์**

สรุปและเรียบเรียงองค์ความรู้เชิงลึกจากบทเรียนของช่อง [AI Video School](https://www.youtube.com/@aivideoschool)

# **1\. หัวใจหลักของการเขียน Prompt: "หยุดนั่งเขียน Prompt เองทั้งหมด"**

อ้างอิงแนวคิดสำคัญจากคลิป [The Secret to Better AI Videos: Stop Writing Prompts](http://www.youtube.com/watch?v=cGTBzed4S4w)

* **ศิลปะอยู่ที่วิสัยทัศน์ ไม่ใช่ไวยากรณ์ Prompt:** Prompt เป็นเพียงตัวกลางในการแปลงภาษาภาพยนตร์ในหัวของคุณไปสู่โมเดล AI แทนที่จะเสียเวลาท่องจำชุดคำสั่ง ให้โฟกัสที่การเล่าเรื่อง จังหวะอารมณ์ และมุมมองทางภาพยนตร์ แล้วปล่อยให้ AI ตัวอื่นเป็นผู้เรียบเรียง Prompt ตามหลักการ *"ถ้าคอมพิวเตอร์เป็นคนอ่าน ให้คอมพิวเตอร์เป็นคนเขียน"*  
* **แนวทางการตั้งค่า "Prompt Sidekick" (ผู้ช่วยเขียน Prompt ส่วนตัว):**  
  * **เตรียมข้อมูลตั้งต้น:** เข้าไปยังหน้าคู่มืออย่างเป็นทางการ (Official Prompting Documentation) ของ Google Veo จาก Google DeepMind หรือเอกสาร Gemini แล้วพิมพ์ออกเป็นไฟล์ PDF  
  * **ติดตั้งเข้าสู่ระบบ AI:** นำไฟล์ PDF ดังกล่าวอัปโหลดเข้าไปในส่วน Knowledge ของ **Gemini Gem** (Explore Gems \> New Gem) หรือ **Custom GPT**  
  * **การปรับใช้บนโมเดลฟรี:** หากใช้งาน Gemini, ChatGPT หรือ DeepSeek รุ่นฟรี สามารถแนบไฟล์ PDF เข้าในหน้าต่างแชทได้โดยตรง แต่แนะนำให้เปิดแชทใหม่เสมอเมื่อเริ่มโปรเจกต์ใหม่เพื่อป้องกันปัญหา Context Window อิ่มตัวจนลืมข้อมูลในเอกสาร  
  * **กำหนด System Instructions:** ระบุบทบาทชัดเจนให้ระบบทำหน้าที่เป็น Cinematic Prompt Director คอยแปลงไอเดียภาษาธรรมชาติให้กลายเป็น Prompt สำหรับ Veo ตามไวยากรณ์ในคู่มือ  
* **กระบวนการทำงานแบบ Generate & Iterate:** เมื่อผลลัพธ์วิดีโอที่ได้ยังไม่สมบูรณ์ ไม่จำเป็นต้องนั่งไล่ลบคำเอง ให้จับภาพหน้าจอหรืออธิบายสิ่งที่ต้องการแก้ไขด้วยภาษาคนตรงๆ ส่งกลับไปให้ AI ปรับแก้โครงสร้าง Prompt ใหม่อีกครั้ง

# **2\. โครงสร้างสูตร Prompt และเทคนิคการสั่งงาน Veo ใน Google Flow**

## **โครงสร้างมาตรฐาน 6 องค์ประกอบ (Prompt Formula)**

```
[Cinematography] + [Subject] + [Action] + [Context] + [Style, Lighting & Ambiance] + [Audio & Dialogue]
```

* **Cinematography:** มุมกล้อง การเคลื่อนไหวของกล้อง และระยะโฟกัส  
* **Subject:** ข้อมูลตัวละคร โครงหน้า ริ้วรอย ลักษณะเส้นผม และชุดเครื่องแต่งกาย  
* **Action:** กิริยาการเคลื่อนไหว อากัปกิริยา และการแสดงอารมณ์  
* **Context:** สถานที่ ภูมิหลัง สภาพแวดล้อม และพร็อพประกอบฉาก  
* **Style, Lighting & Ambiance:** สไตล์การจัดแสง อุณหภูมิสี บรรยากาศ และมิติของภาพ  
* **Audio & Dialogue:** บทพูด เสียงรอบข้าง (Ambience) และซาวด์เอฟเฟกต์เฉพาะจุด

## **เทคนิคการเขียน Prompt ขั้นสูง**

* **Modular Prompting (การแยกคำสั่งเป็น 3 บล็อกอิสระ):**  
  * *Core Character Prompt:* บรรยายโครงหน้า ดวงตา ริ้วรอย และทรงผมโดยละเอียด ละเว้นการใส่ชุดเสื้อผ้าไว้ในบล็อกนี้เพื่อให้สามารถสลับเปลี่ยนชุดในแต่ละฉากได้อิสระ  
  * *Core Voice Prompt:* ควบคุมโทนเสียงและบุคลิกการพูด เช่น `warm, slightly raspy, and gravelly, tinged with thoughtful curiosity`  
  * *Core Style Prompt:* กำหนดภาพลักษณ์ทางเทคนิค เช่น `cinematic style shot in 35mm` หรือ `high-end documentary interview scene`  
* **การกำกับบทพูดควบคู่คำบอกอารมณ์:** วางคำกริยาแสดงอารมณ์ไว้หน้าประโยคคำพูดเสมอ เช่น `regretfully` หรือ `smiles in amusement` เพื่อช่วยให้ AI สร้างสีหน้าและแววตาระหว่างพูดได้เป็นธรรมชาติ  
* **การระบุชื่อกล้องจริง (Camera Models):** การระบุโมเดลกล้องระดับโปรดักชัน เช่น `shot on ARRI Alexa` ช่วยให้ผลลัพธ์ยึดโยงกับ Metadata ภาพถ่ายภาพยนตร์ระดับสูง ส่งผลให้ไดนามิกเรนจ์และโทนสีสมจริงยิ่งขึ้น  
* **การเลี่ยงระบบ Content Filter:** คำศัพท์บางประเภทอาจกระตุ้นระบบความปลอดภัยโดยไม่ตั้งใจ เช่น คำว่า `intimate camera movement` หรือการบรรยายฉากในห้องน้ำตอนดึก ให้เปลี่ยนไปใช้คำกลางๆ เช่น `gentle camera motion` และระบุชุดนอนหรือสภาพแวดล้อมให้ดูเป็นทางการมากขึ้น

# **3\. พื้นฐานการใช้งาน Google Flow และการบริหารเครดิต**

อ้างอิงจากคลิป [Veo Tips for Google Flow](http://www.youtube.com/watch?v=ABa6Wbry94Y) และ [How to Create Single Continuous Shots with Veo in Google Flow](http://www.youtube.com/watch?v=6iBc4aoiwf4)

## **ตารางเปรียบเทียบโหมดการประมวลผลของ Veo**

| โหมดการทำงาน | อัตราใช้เครดิต | ระบบเสียง | จุดเด่น | กรณีการใช้งานที่เหมาะสม |
| :---- | :---- | :---- | :---- | :---- |
| **Veo 3 Quality** | \~100 เครดิต/คลิป | มีเสียงพูดและซาวด์ | คมชัดสูงสุด คุมหน้าตาได้นิ่งที่สุด | ช็อตเปิดเรื่อง (Opening Shot) หรือ Hero Shot สำหรับตั้งต้น Jump To |
| **Veo 3 Fast** | \~20 เครดิต/คลิป | มีเสียงพูดและซาวด์ | ราคาถูกกว่า 5 เท่า ภาพสวยใกล้เคียง Quality | ช็อตทั่วไป การทดลองไอเดีย และการทดสอบ Prompt หลายรอบ (Iterate) |
| **Veo 2 Fast** | \~10 เครดิต/คลิป | ไม่มีเสียง (Silent) | ฟีเจอร์ Extend ต่อความยาววิดีโอได้เนียนที่สุด | ช็อตลองเทคเดินต่อเนื่อง หรือดึงกล้องถอยหลังจบฉากโดยใช้ดนตรีแทน |

## **Project vs Scene Builder และการบริหารจัดการไฟล์**

* **Project:** ทำหน้าที่เป็นคลังจัดเก็บคลิปวิดีโอทั้งหมดที่เจนออกมา  
* **Scene Builder:** ออกแบบมาเพื่อการเชื่อมต่อช็อต (Extend และ Jump To) ไม่ใช่ซอฟต์แวร์ตัดต่อแบบ Nonlinear Editor (NLE)  
* **ข้อจำกัดสำคัญ:** การรีโหลดหน้าเว็บอาจทำให้ไทม์ไลน์ใน Scene Builder สูญหาย และการกด Add to Scene จากด้านล่างจะทำให้หน้าเว็บเด้งกลับไปด้านบนสุด  
* **ลำดับขั้นตอนการทำงานจริง (Recommended Workflow):** ใช้ Google Flow เพื่อผลิตคลิปและเชื่อมโยงฉาก จากนั้นดาวน์โหลดคลิปทั้งหมดไปประกอบ จัดจังหวะ และใส่เสียงในโปรแกรมตัดต่อเฉพาะทาง เช่น CapCut, DaVinci Resolve หรือ Final Cut Pro

# **4\. เจาะลึก 4 เทคนิคหลักใน Google Flow**

## **เทคนิคที่ 1: การใช้ฟีเจอร์ "Jump To" เพื่อคุมหน้าตัวละครและเปลี่ยนฉาก**

อ้างอิงจากคลิป [Make Consistent Characters & Scenes with Google Flow's "Jump To"](http://www.youtube.com/watch?v=ubg6aNKeMjM)

* **ขั้นตอนการทำงาน:**  
  * เจนช็อตต้นแบบ (Opening Shot) ด้วย **Veo 3 Quality** จนได้หน้าตาและเครื่องแต่งกายที่สมบูรณ์  
  * กด **Add to Scene** จากนั้น Trim คลิปให้เฟรมสุดท้ายหยุดตรงจังหวะที่เห็นใบหน้าและชุดของตัวละครชัดเจนที่สุด  
  * กดเครื่องหมาย `+` เลือกคำสั่ง **Jump To** ระบบจะเล่นภาพเดิมต่อสั้นๆ 0.5–3 วินาที แล้วตัดสลับเข้าสู่ฉากใหม่ตาม Prompt ที่ระบุ (สามารถกดส่งคำสั่งได้พร้อมกันราว 5 คิว)  
* **4 กฎเหล็กของ Jump To:**  
  * **ขึ้นต้นด้วยฉากใหม่เสมอ:** ระบุสภาพแวดล้อมใหม่เป็นคำแรก เช่น `Inside a neighborhood coffee shop...` เพื่อสั่งให้ระบบสลับฉากทันที ป้องกันปัญหาฉากเก่าละลายปนกับฉากใหม่ (Scenery Morphing)  
  * **ยึดคลิปแรกสุดเป็นจุดเริ่มต้นเสมอ:** ห้ามนำคลิปที่เกิดจาก Jump To ไปสั่ง Jump To ต่อเนื่องเป็นทอดๆ เพราะใบหน้าจะค่อยๆ เพี้ยน ให้กลับไปใช้ Opening Shot ต้นฉบับเป็นฐานเสมอ  
  * **สูตรคุมโลเคชันเดิมแต่เปลี่ยนเวลา:** ขึ้นต้น Prompt ด้วยโครงสร้าง `Same [สถานที่], but now it's [ช่วงเวลา]...` เช่น `"Same kitchen, but now it's morning. The woman cracks an egg in a small empty cast iron frying pan."` ระบบจะจดจำโครงสร้างห้องเดิมได้แม่นยำ  
  * **ผลพลอยได้เรื่องเสียง:** การคุมหน้าตาตัวละครได้นิ่งผ่าน Jump To จะช่วยให้ระบบรักษาเอกลักษณ์ของน้ำเสียงเดิมไว้ได้โดยอัตโนมัติ

## **เทคนิคที่ 2: การสร้างช็อตลองเทคต่อเนื่อง (Single Continuous Shots)**

อ้างอิงจากคลิป [How to Create Single Continuous Shots with Veo in Google Flow](http://www.youtube.com/watch?v=6iBc4aoiwf4)

### **ทางเลือกที่ 2A: Clip Extension (เริ่มด้วย Veo 3 แล้วยืดต่อด้วย Veo 2\)**

* **เป้าหมาย:** สร้างช็อตเคลื่อนไหวยาว 30–60 วินาทีแบบไร้รอยต่อ โดยมีเสียงพูดเปิดเรื่องแล้วตามด้วยดนตรีประกอบ  
* **ขั้นตอน:** เจนคลิปแรกด้วย Veo 3 (เน้นบทพูด) ส่งเข้า Scene Builder แล้วกด `+` เลือก **Extend** โดยสลับโมเดลเป็น **Veo 2 Fast** จากนั้นพิมพ์อธิบายการเคลื่อนไหวของกล้องและองค์ประกอบใหม่ที่ทยอยปรากฏ  
* **การแก้ปัญหาตัวละครหยุดนิ่ง:** หากเฟรมสุดท้ายดูเหมือนตัวละครยืนนิ่ง ระบบมักจะสั่งให้หยุดเดิน ให้เลื่อน Trim ย้อนกลับไปในจังหวะที่ขากำลังก้าว แล้วจึงกด Extend  
* **Outro Trick:** ใช้ Veo 2 Fast ต่อท้ายคลิปบทพูดด้วยคำสั่ง `camera slowly pulls back` เพื่อสร้างช็อตปล่อยอารมณ์จบฉากด้วยต้นทุนเพียง 10 เครดิต

### **ทางเลือกที่ 2B: Last Frame to First Frame (Frames to Video ด้วย Veo 3\)**

* **เป้าหมาย:** สร้างช็อตลองเทคต่อเนื่องที่มีเสียงพูดกำกับตลอดทั้งความยาวคลิป  
* **ขั้นตอน:** เปิดคลิปแรกใน Scene Builder เลื่อนไปช่วงท้ายแล้วกด **Save frame as asset** จากนั้นสลับไปหน้าสร้างคลิป เลือกโหมด **Frames to Video** ใส่ภาพที่บันทึกไว้ในช่อง **Start Frame** (ปล่อย End Frame ว่างไว้) แล้วใส่ Prompt สั่งการต่อไป  
* **การลดปัญหาภาพเสื่อมสภาพ (Degradation):**  
  * บังคับใช้ **Veo 3 Quality** เสมอเพื่อรักษาความคมชัดและป้องกันอาการหน้าตัวละครเปลี่ยนรูป  
  * เลือกบันทึกเฟรมก่อนจบคลิปประมาณ 0.25 วินาทีที่ดวงตาของตัวละครยังคมชัดและไม่เบลอจากการเคลื่อนไหว แล้วนำไปเชื่อมต่อกันในโปรแกรมตัดต่อภายนอก

## **เทคนิคที่ 3: การล็อกหน้าตัวละครด้วยคำบรรยายละเอียด (Image Analysis \+ Gemini)**

อ้างอิงจากคลิป [How to Make Consistent Characters in Veo 3](http://www.youtube.com/watch?v=RK-989PgFk4)

* เหมาะสำหรับโปรเจกต์ที่ต้องพึ่งพา Text-to-Video เป็นหลัก เช่น สารคดีเชิงสัมภาษณ์  
* นำภาพตัวละครต้นแบบอัปโหลดเข้าสู่ระบบวิเคราะห์ภาพ เช่น Google Whisk เพื่อดึงโครงสร้างคำบรรยายในมุมมองของโมเดล Google  
* ส่งภาพถ่าย Prompt ดั้งเดิม และผลวิเคราะห์ให้ **Gemini** เรียบเรียงเป็น Core Description ความยาวละเอียด พร้อมกำหนดแนวทาง Voice Prompt  
* นำชุดข้อความดังกล่าวไปใส่ไว้ในส่วนต้นของ Prompt ทุกครั้งที่ตัวละครนั้นปรากฏตัว

## **เทคนิคที่ 4: การใช้งาน "Ingredients to Video"**

อ้างอิงจากคลิป [Veo Tips for Google Flow](http://www.youtube.com/watch?v=ABa6Wbry94Y)

* ฟีเจอร์ที่รองรับการอัปโหลดหรือสร้างภาพวัตถุดิบแยกกันสูงสุด 3 ชิ้น (เช่น ภาพตัวละคร, ภาพสภาพแวดล้อมฉากหลัง, และภาพพร็อพเฉพาะทาง)  
* AI จะหลอมรวมทั้งสามองค์ประกอบเข้าสู่วิดีโอเดียวกัน ช่วยให้ควบคุมความต่อเนื่องของฉากหลังและตัวละครข้ามช็อตได้มีประสิทธิภาพยิ่งขึ้น

# **5\. การแก้ปัญหาเฉพาะหน้าและงาน Post-Production**

* **การลบซับไตเติลที่ระบบสร้างขึ้นมาเอง (Unwanted Subtitles):**  
  * คำสั่งเชิงปฏิเสธ เช่น `no subtitles` มักไม่ได้ผลอย่างสมบูรณ์  
  * **วิธีแก้ไขที่ดีที่สุด:** นำคลิปเข้า CapCut ไปที่แถบ **Video** \> **AI Remove** แล้วใช้แปรง Quick Brush ป้ายทับบริเวณตัวอักษรเพื่อลบออกอย่างแนบเนียน  
  * **วิธีสำรอง:** นำคลิปไปผ่าน Inpainting Brush ในเครื่องมือของ Runway  
* **การคุมเสียงพากย์ให้คงที่ 100%:**  
  * หากเสียงพูดจาก Veo 3 มีสำเนียงหรือระดับเสียงไม่สม่ำเสมอ ให้รวมเสียงตัวละครจากเทคที่ดีที่สุดให้ได้ความยาวอย่างน้อย 10 วินาที  
  * นำไฟล์เสียงไปสร้างโมเดลเสียงเฉพาะบุคคลผ่านระบบ **Voice Cloning** ของ ElevenLabs  
  * เจนเสียงบทพูดใหม่ทั้งหมดแล้วนำไปวางแทนที่เสียงเดิมบนไทม์ไลน์ของโปรแกรมตัดต่อ  
* **การลบดนตรีประกอบที่ติดมากับคลิป:** ใช้เครื่องมือ Vocal/Music Separation ด้วย AI ภายใน CapCut เพื่อดึงเฉพาะเสียงพูดไว้และตัดเสียงดนตรีออก

# **6\. คลังตัวอย่าง Prompt ต้นฉบับจาก AI Video School**

## **ช็อตลองเทคบนขบวนรถไฟ (Trainwalking Project)**

*คำอธิบาย: ใช้สำหรับสร้างช็อตเปิดเรื่องด้วย Veo 3 แล้วยืดความยาวต่อเนื่องด้วย Veo 2 เพื่อให้กล้องเคลื่อนที่ผ่านโบกี้รถไฟ*

```
Interior of a vintage passenger train car. Warm, golden light flickers from overhead bulbs, casting long, soft shadows on polished wooden panels and plush red seats. The camera faces down the aisle, eye-level. In the foreground, a young PA stands holding a clapperboard. She raises the clapper, and says, "Okay, here we go — one minute, no cuts, walking all the way through the train." She snaps the clapper shut. Immediately behind her stands an asian woman in her mid-30s, slightly short, with a round, expressive face and dark, observant eyes. She wears a tailored navy conductor uniform with a crisp white shirt with a slim red tie, and a simple black-brimmed conductor's cap. Her posture is upright but relaxed.
```

*คำสั่ง Extend ด้วย Veo 2 Fast:*

```
Camera tracking motion as the conductor walks down the aisle revealing more passengers. The passengers are all anthropomorphic animals. She smiles in amusement.
```

## **การควบคุมตัวละครและสลับฉากด้วย Jump To (Mara, Today Project)**

*คำอธิบาย: ตัวอย่างการสร้าง Opening Shot ด้วย Veo 3 Quality เพื่อใช้เป็นต้นแบบสำหรับการตัดสลับฉาก*

```
Medium close-up observational shot. Camera begins gently behind the woman, capturing her tall frame, comfortably and naturally proportioned, shoulders relaxed, standing easily as she gazes thoughtfully toward the softly glowing sunset. She wears a comfortable grey hoodie over a periwinkle-colored t-shirt, which rests naturally against her frame, suggesting relaxed confidence and quiet comfort in her own skin. Her short tousled blonde hair is loosely parted, natural waves moving subtly in the gentle breeze. Slowly and gracefully, the camera arcs around her side, gently framing her face.
```

*คำสั่ง Jump To สลับสู่สถานที่ใหม่ (ขึ้นต้นด้วยสถานที่ใหม่):*

```
Inside a neighborhood coffee shop, the woman stands at the counter ordering a drink, warm morning sunlight streaming through the front window...
```

*คำสั่ง Jump To โลเคชันเดิมแต่เปลี่ยนช่วงเวลา:*

```
Same kitchen, but now it's morning. The woman cracks an egg in a small empty cast iron frying pan.
```

## **การล็อกหน้าตัวละครแนวสารคดีสัมภาษณ์ (Aram Project)**

*คำอธิบาย: ตัวอย่างการลงรายละเอียดลักษณะทางกายภาพอย่างลึกซึ้งสำหรับ Text-to-Video เพื่อให้ได้โครงหน้าและน้ำเสียงเดิมทุกครั้ง*

```
High-end documentary interview scene. A medium close-up shot frames Aram, a 72 year old Armenian farmer, with a deeply lined face that speaks to a life of experience. His skin tone is fair, with prominent wrinkles etched across his forehead, around his deep-set, dark brown eyes, and framing his mouth. He has unkempt, moppy dark gray hair with a natural, slightly messy texture. His nose is distinct and slightly crooked. His lips are thin and typically set in a neutral or subtly expressive manner. He has a light stubble of gray facial hair on his chin and upper lip. His overall facial structure conveys a sense of thoughtful character and resilience. He looks thoughtfully, slightly off-camera as if speaking to an interviewer. The lighting is professional and soft, characteristic of a high-quality documentary, perhaps using softbox lighting to create a clear and flattering illumination on his face. The background is a tastefully arranged interior, subtly blurred to maintain focus on Aram. Aram speaks, his expression reflective, his voice warm, slightly raspy, and gravelly, tinged with thoughtful curiosity: "I used to wake up and worry about all of the things I needed to do that day."
```

## **แนวคอนเทนต์ไวรัลสไตล์เซลฟี่ (Influencer & Viral Concepts)**

*คำอธิบาย: ตัวอย่างการจำลองมุมกล้องแบบ Handheld และการพูดคุยกับกล้องหน้าโดยตรงผ่าน Veo 3*

*ตัวอย่างที่ 1: เยติอินฟลูเอนเซอร์กลางหิมะ*

```
A selfie-style video of a cheerful Yeti with thick white fur standing in the snowy town square of an alpine lodge village. Colorful wooden chalets with twinkling lights and snow-covered roofs surround the Yeti. Holding a smartphone close, the Yeti looks into the camera and says, 'You've probably seen a lot of videos like this and Veo 3 is how they're done.' The camera gently bobs with natural handheld movement. Warm golden light from the lodge windows contrasts with the cool snow tones, creating a cozy winter ambiance. The mood is playful and casually confident, like a viral influencer moment captured in the wild.
```

*ตัวอย่างที่ 2: ดาวิดและโกลิแอทในสนามรบ*

```
A cinematic selfie-style video of a 22 year old, DAVID, in historically accurate ancient Israelite attire—simple linen tunic, leather sling at his waist—standing on a dusty battlefield with hills in the distance. Behind him, the towering figure of 12 foot tall GOLIATH looms in full Philistine armor, holding a massive spear and shield, his expression skeptical but curious. There are a couple of normal sized soldiers next to him to accentuate his height.
```

## **คำสั่งสำหรับ Gemini เพื่อสร้างชุด Core Prompt**

*คำอธิบาย: นำข้อความคำสั่งนี้ไปใช้ในแชทเพื่อสร้างโครงสร้างตัวละครและรูปแบบสไตล์ภาพยนตร์*

```
Here is the image of my character, the original prompt I used, and the image description. Please provide: (1) a detailed Veo core prompt focusing only on the character's face and physical appearance (exclude wardrobe so I can change outfits across scenes), (2) a core prompt describing their consistent voice, and (3) a core cinematic style prompt shot in 35mm.
```

# **7\. แหล่งข้อมูลอ้างอิง**

* [How to Create Single Continuous Shots with Veo in Google Flow](http://www.youtube.com/watch?v=6iBc4aoiwf4)  
* [Make Consistent Characters & Scenes with Google Flow's "Jump To"](http://www.youtube.com/watch?v=ubg6aNKeMjM)  
* [Veo Tips for Google Flow: Extending Clips, Fast vs Quality Mode, Ingredients to Video](http://www.youtube.com/watch?v=ABa6Wbry94Y)  
* [How to Make Consistent Characters in Veo 3](http://www.youtube.com/watch?v=RK-989PgFk4)  
* [The Secret to Better AI Videos: Stop Writing Prompts](http://www.youtube.com/watch?v=cGTBzed4S4w)  
* แพลตฟอร์มการทำงาน: [Google Flow](https://labs.google/fx/tools/flow)

