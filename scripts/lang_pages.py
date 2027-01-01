# -*- coding: utf-8 -*-
"""외국어 첫 화면 5종(en·ja·zh·vi·hi) 생성기 — 2026-12-24.

원문 = index.html(업무분야·변호사 소개)·intl.html(국제 업무). 원문이 바뀌면 이 파일의
번역을 고친 뒤 `python scripts/lang_pages.py` 로 다시 만든다.
EMAIL 이 빈 문자열이면 이메일 줄은 표시하지 않는다.
"""
from pathlib import Path
import html, json

ROOT = Path(__file__).resolve().parent.parent
EMAIL = "dearhn@gmail.com"  # 2026-12-26 lawmri님 지정
FACEBOOK = "https://www.facebook.com/haengnampark"  # 2026-12-26 lawmri님 지정(프로필 — 메신저로 메시지)
TEL1, TEL2 = "+82-51-507-3353", "+82-51-507-3354"
KAKAO = "https://pf.kakao.com/_pQZxlG/chat"
NAVER = "https://talk.naver.com/W5TLFR"
FORM = "https://buganglaw.com/?type=%EA%B5%AD%EC%A0%9C%C2%B7%EC%B6%9C%EC%9E%85%EA%B5%AD%C2%B7%EC%99%B8%EA%B5%AD%EC%9D%B8#apply"
LANGS = [("en", "English"), ("ja", "日本語"), ("zh", "中文"), ("vi", "Tiếng Việt"), ("hi", "हिन्दी")]
HTML_LANG = {"en": "en", "ja": "ja", "zh": "zh-Hans", "vi": "vi", "hi": "hi"}

T = {}

T["en"] = dict(
    l_fb='Facebook Messenger', msg='Foreign clients can also send their questions by email or through Facebook Messenger, in English or your own language. We will read them and reply.',
    title="Bugang Law Office, Busan Korea — Lawyers for Foreign Residents",
    desc="Bugang Law Office in Busan, Korea helps foreign residents with criminal cases, immigration and stay-permit issues, medical malpractice, insurance claims, damages and international disputes. Call +82-51-507-3353.",
    office="Bugang Law Office", h1="Legal help in Korea for foreign residents",
    lead="Bugang Law Office in Busan, Korea, helps foreign residents and people involved in cases in Korea. We handle criminal investigations and trials, immigration and stay-permit disadvantages, medical malpractice, insurance claims and damages, and marine insurance or international trade disputes. Our attorneys review your records before advising you.",
    btn_call="Call +82-51-507-3353", btn_form="Online consultation",
    intl_h="Services for foreign residents",
    intl=["Criminal cases involving foreign nationals (investigation and trial)",
          "Responses to disadvantageous stay-permit and immigration decisions",
          "Medical malpractice, insurance claims and damages for foreign nationals",
          "Marine insurance and international trade disputes"],
    areas_h="Practice areas",
    areas=[("Medical & healthcare", "Medical malpractice suits, medical law and medical criminal cases, licence and administrative sanctions, pharmacists and pharmaceutical companies"),
           ("Insurance", "Insurance lawsuits, indemnity and cancer insurance, marine and cargo insurance, accident and life insurance, auto insurance, insurance fraud"),
           ("Stalking & sexual offences", "Stalking offences and provisional measures, indecent assault, acquittal / non-prosecution defence"),
           ("Industrial accidents", "Industrial accidents and the Serious Accidents Punishment Act, occupational safety, unfair dismissal, workplace harassment"),
           ("DUI & traffic accidents", "Drunk driving, traffic accidents causing injury or death, driving without a licence"),
           ("Damages & civil cases", "Compensation and damages, lease and jeonse fraud, real estate, product liability, professional liability"),
           ("Criminal defence", "Police and prosecution investigations, criminal trials, acquittal and non-prosecution"),
           ("Divorce & inheritance", "Divorce and consolation money, division of property, inheritance and forced heirship (yuryubun)")],
    att_h="Our attorneys",
    park_name="Park Haeng-nam", park_role="Representative Attorney",
    park=["Medical and insurance specialist attorney (specialist fields registered with the Korean Bar Association: Medical Law and Insurance Law, registered 2010, renewed 2015). About 20 years of practice, centred on medical and insurance litigation.",
          "Passed the 42nd Korean Bar Examination and completed the Judicial Research and Training Institute (32nd class). Passed the 8th Certified Labor Attorney examination; registered patent attorney.",
          "Currently a public-interest member of the Busan Regional Labor Relations Commission, an attorney member of the claims review committee of the Korea Medical Liability Mutual Aid Association, and a member of the legal advisory group of the Busan Regional Employment and Labor Office.",
          "Completed doctoral coursework in law (commercial law) and holds a master's degree in law (marine insurance) from Pusan National University; completed the PIL program at Harvard University.",
          "Formerly adjunct professor at Pusan National University Law School and Busan Catholic University; director of the Korean Bar Association (2019–2021); member of the Organ Transplant Ethics Committee, Ministry of Health and Welfare (2018–2022)."],
    kim_name="Kim Hyun-a", kim_role="Attorney",
    kim=["Graduated from the Department of International Legal Affairs and the Law School of Dong-A University; passed the 4th Korean Bar Examination.",
         "Member of the Foreign Resident Ombudsman Council of the Busan Immigration Office; court-appointed defence counsel at the Busan District Court; member of the police investigation review committee of the Gyeongnam Provincial Police Agency."],
    books_h="Books", books="『직장 내 괴롭힘, 어디부터 책임인가』 (Workplace harassment: where does liability begin?, 2026) · 『스토킹, 어디부터 범죄인가?』 (Stalking: where does the crime begin?, co-authored, 2026) — in Korean",
    contact_h="Contact us", l_tel="Phone", l_email="Email", l_addr="Address",
    addr="Room 801, 20 Beobwon-ro, Yeonje-gu, Busan, Republic of Korea (Geoje-dong, near the Busan District Court)",
    l_chat="Chat", kakao="KakaoTalk", naver="Naver TalkTalk", l_form="Online form",
    form_txt="Consultation request form (Korean page)",
    note="Please tell us your preferred language when you contact us, and we will arrange how to proceed (for example, an interpreter). Video consultations (e.g. ZOOM) are available.",
    disc="This page is a translation of the Korean website. If there is any difference, the Korean version prevails. Each case requires a different procedure.",
    ko="한국어", sw="Language")

T["ja"] = dict(
    l_fb='Facebook メッセンジャー', msg='外国人の方は、メールまたはFacebookメッセンジャーでご質問をお送りいただくこともできます（日本語・英語可）。内容を確認のうえご返信します。',
    title="法律事務所 阜江（プガン）釜山 — 韓国在住外国人のための弁護士",
    desc="韓国・釜山の法律事務所阜江は、外国人の刑事事件、在留・出入国、医療事故、保険金、損害賠償、国際紛争を扱います。お電話 +82-51-507-3353。",
    office="法律事務所 阜江（プガン）", h1="韓国に住む外国人の方の法律相談",
    lead="韓国・釜山の法律事務所阜江（プガン）は、韓国に住む外国人や韓国で事件に関わった方を支援しています。刑事事件の捜査・裁判、在留・出入国に関する不利益処分、医療事故、保険金・損害賠償、海上保険・国際取引の紛争を扱います。弁護士が記録を検討したうえでご相談に応じます。",
    btn_call="電話 +82-51-507-3353", btn_form="オンライン相談申込",
    intl_h="外国人の方への主な業務",
    intl=["外国人の刑事事件（捜査・裁判）への対応", "在留・出入国に関する不利益処分への対応",
          "外国人の医療事故・保険金・損害賠償", "海上保険・国際取引の紛争"],
    areas_h="業務分野",
    areas=[("医療・保健", "医療事故・医療訴訟、医療法・医療刑事事件、免許・行政処分、薬剤師・製薬会社"),
           ("保険", "保険訴訟、実損・がん保険、海上・積荷保険、傷害・生命保険、自動車保険、保険詐欺"),
           ("ストーカー・強制わいせつ", "ストーカー犯罪・暫定措置、性犯罪・強制わいせつ、無罪・不起訴の弁護"),
           ("重大災害・労災", "労災・重大災害処罰法・産業安全、不当解雇、職場内いじめ"),
           ("飲酒運転・交通事故", "飲酒運転、交通事故（致傷・致死）、無免許運転"),
           ("損害賠償・民事", "損害賠償・補償、チョンセ詐欺・賃貸借・不動産、製造物責任、専門家責任"),
           ("刑事", "捜査段階（警察・検察）の対応、刑事裁判の弁護、無罪・不起訴"),
           ("離婚・財産分与・相続", "離婚・慰謝料、財産分与、相続・遺留分")],
    att_h="弁護士紹介",
    park_name="パク・ヘンナム（Park Haeng-nam）", park_role="代表弁護士",
    park=["医療・保険専門弁護士（大韓弁護士協会 専門分野登録：医療法・保険法、2010年登録・2015年更新）。弁護士経験約20年、医療訴訟・保険訴訟を中心に扱っています。",
          "第42回司法試験合格、司法研修院第32期修了。第8回公認労務士試験合格、弁理士登録。",
          "現在、釜山地方労働委員会 公益委員、医療賠償共済組合 共済審査弁護士委員、釜山地方雇用労働庁 法律諮問団。",
          "釜山大学校 法学博士課程修了（商法）、法学修士（海上保険）、ハーバード大学 PIL課程修了。",
          "釜山大学校法学専門大学院・釜山カトリック大学 兼任教授、大韓弁護士協会 理事（2019〜2021）、保健福祉部 臓器移植倫理委員会 委員（2018〜2022）を歴任。"],
    kim_name="キム・ヒョナ（Kim Hyun-a）", kim_role="弁護士",
    kim=["東亜大学校 法科大学 国際法務学科・同 法学専門大学院卒業、第4回弁護士試験合格。",
         "釜山出入国・外国人庁 外国人在留オンブズマン協議会 委員、釜山地方法院 国選弁護人、慶尚南道警察庁 警察捜査審議委員会 委員。"],
    books_h="著書", books="『직장 내 괴롭힘, 어디부터 책임인가』（職場内いじめ、どこから責任か・2026）・『스토킹, 어디부터 범죄인가?』（ストーカー、どこから犯罪か・共著・2026）— 韓国語",
    contact_h="お問い合わせ", l_tel="電話", l_email="メール", l_addr="住所",
    addr="大韓民国 釜山広域市 蓮堤区 法院路20、801号（巨堤洞・釜山地方法院近く）",
    l_chat="チャット", kakao="カカオトーク", naver="NAVER トーク", l_form="オンライン申込",
    form_txt="相談申込フォーム（韓国語ページ）",
    note="ご連絡の際にご希望の言語をお知らせいただければ、進め方（通訳など）をご相談します。ZOOMなどのビデオ相談も可能です。",
    disc="このページは韓国語サイトの翻訳です。内容に違いがある場合は韓国語版が優先します。必要な手続は事件ごとに異なります。",
    ko="한국어", sw="言語")

T["zh"] = dict(
    l_fb='Facebook Messenger', msg='外国人也可以通过电子邮件或 Facebook Messenger 发送咨询（可使用中文或英文），我们确认内容后会回复您。',
    title="釜山 阜江律师事务所 — 为在韩外国人提供法律服务",
    desc="韩国釜山阜江律师事务所为外国人处理刑事案件、出入境与滞留、医疗事故、保险金、损害赔偿及国际纠纷。电话 +82-51-507-3353。",
    office="阜江律师事务所（Bugang）", h1="为在韩国的外国人提供法律帮助",
    lead="韩国釜山的阜江律师事务所（Bugang）为在韩国居住或在韩国遇到案件的外国人提供帮助，包括刑事侦查与审判、出入境及滞留不利处分、医疗事故、保险金与损害赔偿，以及海上保险和国际交易纠纷。律师在审阅案件材料后为您提供咨询。",
    btn_call="电话 +82-51-507-3353", btn_form="网上咨询申请",
    intl_h="面向外国人的主要业务",
    intl=["外国人刑事案件（侦查·审判）应对", "滞留·出入境相关不利处分应对",
          "外国人医疗事故·保险金·损害赔偿", "海上保险·国际交易纠纷"],
    areas_h="业务领域",
    areas=[("医疗·保健", "医疗事故与医疗诉讼、医疗法与医疗刑事案件、执照与行政处分、药师与制药企业"),
           ("保险", "保险诉讼、实损与癌症保险、海上与货物保险、伤害与人寿保险、汽车保险、保险欺诈"),
           ("跟踪骚扰·强制猥亵", "跟踪骚扰犯罪与临时措施、性犯罪与强制猥亵、无罪·不起诉辩护"),
           ("重大灾害·工伤", "工伤与《重大灾害处罚法》、产业安全、不当解雇、职场霸凌"),
           ("酒驾·交通事故", "酒后驾驶、交通事故（致伤·致死）、无证驾驶"),
           ("损害赔偿·民事", "损害赔偿与补偿、全租诈骗·租赁·房地产、产品责任、专业人员责任"),
           ("刑事", "侦查阶段（警察·检察）应对、刑事审判辩护、无罪·不起诉"),
           ("离婚·财产分割·继承", "离婚与精神损害赔偿、财产分割、继承与特留份")],
    att_h="律师介绍",
    park_name="Park Haeng-nam（朴律师）", park_role="代表律师",
    park=["医疗·保险专业律师（大韩律师协会专业领域登记：医疗法·保险法，2010年登记、2015年更新）。执业约20年，以医疗诉讼和保险诉讼为主。",
          "第42届司法考试合格，司法研修院第32期结业。第8届公认劳务士考试合格，已登记为专利代理人（辨理士）。",
          "现任釜山地方劳动委员会公益委员、医疗赔偿互助组合互助审查律师委员、釜山地方雇佣劳动厅法律咨询团成员。",
          "釜山大学法学博士课程结业（商法）、法学硕士（海上保险），哈佛大学 PIL 课程结业。",
          "曾任釜山大学法学专门研究生院及釜山天主教大学兼职教授、大韩律师协会理事（2019–2021）、保健福祉部器官移植伦理委员会委员（2018–2022）。"],
    kim_name="Kim Hyun-a（金律师）", kim_role="律师",
    kim=["毕业于东亚大学法学院国际法务学科及东亚大学法学专门研究生院，第4届律师考试合格。",
         "现任釜山出入境·外国人厅外国人滞留监察员协议会委员、釜山地方法院国选辩护人、庆尚南道警察厅警察侦查审议委员会委员。"],
    books_h="著作", books="『직장 내 괴롭힘, 어디부터 책임인가』（职场霸凌，从何处开始承担责任·2026）·『스토킹, 어디부터 범죄인가?』（跟踪骚扰，从何处开始构成犯罪·合著·2026）— 韩文",
    contact_h="联系方式", l_tel="电话", l_email="电子邮件", l_addr="地址",
    addr="大韩民国 釜山广域市 莲堤区 法院路20号 801室（巨堤洞，釜山地方法院附近）",
    l_chat="在线聊天", kakao="KakaoTalk", naver="Naver TalkTalk", l_form="网上申请",
    form_txt="咨询申请表（韩文页面）",
    note="联系时请告知您希望使用的语言，我们会与您商定沟通方式（如翻译）。也可通过 ZOOM 等进行视频咨询。",
    disc="本页为韩文网站的翻译。如内容有出入，以韩文版为准。每个案件所需的程序各不相同。",
    ko="한국어", sw="语言")

T["vi"] = dict(
    l_fb='Facebook Messenger', msg='Người nước ngoài cũng có thể gửi câu hỏi qua email hoặc Facebook Messenger (bằng tiếng Việt hoặc tiếng Anh). Chúng tôi sẽ xem nội dung và trả lời.',
    title="Văn phòng Luật Bugang, Busan — Luật sư cho người nước ngoài tại Hàn Quốc",
    desc="Văn phòng Luật Bugang tại Busan, Hàn Quốc hỗ trợ người nước ngoài về vụ án hình sự, cư trú và xuất nhập cảnh, sự cố y tế, tiền bảo hiểm, bồi thường thiệt hại và tranh chấp quốc tế. Điện thoại +82-51-507-3353.",
    office="Văn phòng Luật Bugang", h1="Hỗ trợ pháp lý cho người nước ngoài tại Hàn Quốc",
    lead="Văn phòng Luật Bugang tại Busan, Hàn Quốc hỗ trợ người nước ngoài sinh sống tại Hàn Quốc hoặc có vụ việc tại Hàn Quốc: điều tra và xét xử hình sự, các quyết định bất lợi về cư trú và xuất nhập cảnh, sự cố y tế, tiền bảo hiểm và bồi thường thiệt hại, tranh chấp bảo hiểm hàng hải và thương mại quốc tế. Luật sư sẽ xem xét hồ sơ trước khi tư vấn.",
    btn_call="Gọi +82-51-507-3353", btn_form="Đăng ký tư vấn trực tuyến",
    intl_h="Dịch vụ chính cho người nước ngoài",
    intl=["Vụ án hình sự liên quan đến người nước ngoài (điều tra và xét xử)",
          "Ứng phó với quyết định bất lợi về cư trú và xuất nhập cảnh",
          "Sự cố y tế, tiền bảo hiểm và bồi thường thiệt hại cho người nước ngoài",
          "Tranh chấp bảo hiểm hàng hải và thương mại quốc tế"],
    areas_h="Lĩnh vực hành nghề",
    areas=[("Y tế · Sức khỏe", "Sự cố và kiện tụng y tế, luật y tế và vụ án hình sự y tế, giấy phép và xử phạt hành chính, dược sĩ và công ty dược"),
           ("Bảo hiểm", "Kiện tụng bảo hiểm, bảo hiểm thực tổn và ung thư, bảo hiểm hàng hải và hàng hóa, bảo hiểm tai nạn và nhân thọ, bảo hiểm ô tô, gian lận bảo hiểm"),
           ("Theo dõi quấy rối · Cưỡng ép dâm ô", "Tội theo dõi quấy rối và biện pháp tạm thời, tội phạm tình dục, bào chữa vô tội và không truy tố"),
           ("Tai nạn lao động", "Tai nạn lao động và Luật xử phạt tai nạn nghiêm trọng, an toàn lao động, sa thải trái pháp luật, quấy rối nơi làm việc"),
           ("Lái xe say rượu · Tai nạn giao thông", "Lái xe khi say rượu, tai nạn giao thông gây thương tích hoặc tử vong, lái xe không bằng lái"),
           ("Bồi thường · Dân sự", "Bồi thường thiệt hại, lừa đảo tiền đặt cọc thuê nhà (jeonse), bất động sản, trách nhiệm sản phẩm, trách nhiệm nghề nghiệp"),
           ("Hình sự", "Ứng phó giai đoạn điều tra (cảnh sát, viện kiểm sát), bào chữa tại tòa, vô tội và không truy tố"),
           ("Ly hôn · Chia tài sản · Thừa kế", "Ly hôn và tiền bồi thường tinh thần, phân chia tài sản, thừa kế và phần thừa kế bắt buộc")],
    att_h="Giới thiệu luật sư",
    park_name="Park Haeng-nam", park_role="Luật sư đại diện",
    park=["Luật sư chuyên về y tế và bảo hiểm (đăng ký lĩnh vực chuyên môn tại Hiệp hội Luật sư Hàn Quốc: Luật Y tế, Luật Bảo hiểm — đăng ký năm 2010, gia hạn năm 2015). Khoảng 20 năm hành nghề, chủ yếu về kiện tụng y tế và bảo hiểm.",
          "Đỗ kỳ thi tư pháp lần thứ 42, hoàn thành Học viện Tư pháp khóa 32. Đỗ kỳ thi chuyên viên lao động được công nhận lần thứ 8; đã đăng ký luật sư sở hữu trí tuệ (sáng chế).",
          "Hiện là ủy viên công ích của Ủy ban Quan hệ Lao động khu vực Busan, ủy viên luật sư của hội đồng thẩm định thuộc Hiệp hội Tương trợ Trách nhiệm Y tế, thành viên nhóm tư vấn pháp lý của Sở Lao động và Việc làm khu vực Busan.",
          "Hoàn thành chương trình tiến sĩ luật (luật thương mại) và thạc sĩ luật (bảo hiểm hàng hải) tại Đại học Quốc gia Pusan; hoàn thành chương trình PIL tại Đại học Harvard.",
          "Từng là giáo sư kiêm nhiệm tại Trường Luật Đại học Quốc gia Pusan và Đại học Công giáo Busan; ủy viên ban điều hành Hiệp hội Luật sư Hàn Quốc (2019–2021); ủy viên Ủy ban Đạo đức Ghép tạng, Bộ Y tế và Phúc lợi (2018–2022)."],
    kim_name="Kim Hyun-a", kim_role="Luật sư",
    kim=["Tốt nghiệp Khoa Pháp vụ Quốc tế và Trường Luật của Đại học Dong-A; đỗ kỳ thi luật sư lần thứ 4.",
         "Ủy viên Hội đồng Thanh tra viên về cư trú của người nước ngoài thuộc Cục Xuất nhập cảnh Busan; luật sư bào chữa chỉ định tại Tòa án Quận Busan; ủy viên Ủy ban thẩm định điều tra của Sở Cảnh sát tỉnh Gyeongnam."],
    books_h="Sách", books="『직장 내 괴롭힘, 어디부터 책임인가』 (Quấy rối nơi làm việc: trách nhiệm bắt đầu từ đâu, 2026) · 『스토킹, 어디부터 범죄인가?』 (Theo dõi quấy rối: từ đâu là tội phạm, đồng tác giả, 2026) — tiếng Hàn",
    contact_h="Liên hệ", l_tel="Điện thoại", l_email="Email", l_addr="Địa chỉ",
    addr="Phòng 801, số 20 Beobwon-ro, Yeonje-gu, Busan, Hàn Quốc (phường Geoje, gần Tòa án Quận Busan)",
    l_chat="Trò chuyện", kakao="KakaoTalk", naver="Naver TalkTalk", l_form="Đăng ký trực tuyến",
    form_txt="Mẫu đăng ký tư vấn (trang tiếng Hàn)",
    note="Khi liên hệ, vui lòng cho biết ngôn ngữ bạn muốn sử dụng; chúng tôi sẽ thống nhất cách thức (ví dụ: phiên dịch). Có thể tư vấn trực tuyến qua video (ZOOM, v.v.).",
    disc="Trang này là bản dịch của trang web tiếng Hàn. Nếu có khác biệt, bản tiếng Hàn được ưu tiên. Mỗi vụ việc cần thủ tục khác nhau.",
    ko="한국어", sw="Ngôn ngữ")

T["hi"] = dict(
    l_fb='Facebook Messenger', msg='विदेशी नागरिक अपने प्रश्न ईमेल या Facebook Messenger के माध्यम से भी भेज सकते हैं (हिन्दी या अंग्रेज़ी में)। हम उन्हें पढ़कर उत्तर देंगे।',
    title="बुगांग लॉ ऑफ़िस, बुसान — कोरिया में विदेशी निवासियों के लिए वकील",
    desc="दक्षिण कोरिया के बुसान में बुगांग लॉ ऑफ़िस विदेशियों को आपराधिक मामलों, आव्रजन और निवास, चिकित्सा दुर्घटना, बीमा दावे, क्षतिपूर्ति और अंतरराष्ट्रीय विवादों में सहायता करता है। फ़ोन +82-51-507-3353.",
    office="बुगांग लॉ ऑफ़िस", h1="कोरिया में रहने वाले विदेशियों के लिए कानूनी सहायता",
    lead="दक्षिण कोरिया के बुसान में स्थित बुगांग लॉ ऑफ़िस कोरिया में रहने वाले या कोरिया में किसी मामले से जुड़े विदेशियों की सहायता करता है: आपराधिक जाँच और मुकदमे, निवास और आव्रजन से जुड़े प्रतिकूल निर्णय, चिकित्सा दुर्घटना, बीमा राशि और क्षतिपूर्ति, तथा समुद्री बीमा और अंतरराष्ट्रीय व्यापार विवाद। वकील आपके दस्तावेज़ देखने के बाद सलाह देते हैं।",
    btn_call="कॉल करें +82-51-507-3353", btn_form="ऑनलाइन परामर्श आवेदन",
    intl_h="विदेशियों के लिए मुख्य सेवाएँ",
    intl=["विदेशी नागरिकों से जुड़े आपराधिक मामले (जाँच और मुकदमा)", "निवास और आव्रजन से जुड़े प्रतिकूल निर्णयों का जवाब",
          "विदेशी नागरिकों के लिए चिकित्सा दुर्घटना, बीमा राशि और क्षतिपूर्ति", "समुद्री बीमा और अंतरराष्ट्रीय व्यापार विवाद"],
    areas_h="कार्य क्षेत्र",
    areas=[("चिकित्सा · स्वास्थ्य", "चिकित्सा दुर्घटना और मुकदमे, चिकित्सा कानून और चिकित्सा आपराधिक मामले, लाइसेंस और प्रशासनिक कार्रवाई, फ़ार्मासिस्ट और दवा कंपनियाँ"),
           ("बीमा", "बीमा मुकदमे, वास्तविक-हानि और कैंसर बीमा, समुद्री और माल बीमा, दुर्घटना और जीवन बीमा, वाहन बीमा, बीमा धोखाधड़ी"),
           ("पीछा करना (स्टॉकिंग) · यौन अपराध", "स्टॉकिंग अपराध और अस्थायी उपाय, यौन अपराध, निर्दोष सिद्धि और अभियोजन न होने हेतु बचाव"),
           ("औद्योगिक दुर्घटना", "कार्यस्थल दुर्घटना और गंभीर दुर्घटना दंड अधिनियम, औद्योगिक सुरक्षा, अनुचित बर्ख़ास्तगी, कार्यस्थल उत्पीड़न"),
           ("नशे में ड्राइविंग · सड़क दुर्घटना", "शराब पीकर गाड़ी चलाना, चोट या मृत्यु वाली सड़क दुर्घटना, बिना लाइसेंस ड्राइविंग"),
           ("क्षतिपूर्ति · दीवानी मामले", "हर्जाना और मुआवज़ा, किराया जमा (जनसे) धोखाधड़ी, अचल संपत्ति, उत्पाद दायित्व, पेशेवर दायित्व"),
           ("आपराधिक बचाव", "पुलिस और अभियोजन जाँच के दौरान सहायता, आपराधिक मुकदमे में बचाव, निर्दोष सिद्धि और अभियोजन न होना"),
           ("तलाक · संपत्ति बँटवारा · उत्तराधिकार", "तलाक और मानसिक क्षतिपूर्ति, संपत्ति का बँटवारा, उत्तराधिकार और अनिवार्य हिस्सा")],
    att_h="हमारे वकील",
    park_name="पार्क हेंग-नाम (Park Haeng-nam)", park_role="प्रमुख वकील",
    park=["चिकित्सा और बीमा विशेषज्ञ वकील (कोरियाई बार एसोसिएशन में विशेषज्ञ क्षेत्र पंजीकरण: चिकित्सा कानून और बीमा कानून — 2010 में पंजीकृत, 2015 में नवीनीकृत)। लगभग 20 वर्षों का अनुभव, मुख्यतः चिकित्सा और बीमा मुकदमों में।",
          "42वीं कोरियाई न्यायिक परीक्षा उत्तीर्ण, न्यायिक अनुसंधान एवं प्रशिक्षण संस्थान (32वाँ बैच) पूर्ण। 8वीं प्रमाणित श्रम सलाहकार परीक्षा उत्तीर्ण; पंजीकृत पेटेंट अटॉर्नी।",
          "वर्तमान में बुसान क्षेत्रीय श्रम संबंध आयोग के लोकहित सदस्य, चिकित्सा दायित्व पारस्परिक सहायता संघ की समीक्षा समिति के वकील सदस्य, तथा बुसान क्षेत्रीय रोज़गार एवं श्रम कार्यालय के कानूनी सलाहकार समूह के सदस्य।",
          "पुसान नेशनल यूनिवर्सिटी से विधि में डॉक्टरेट पाठ्यक्रम पूर्ण (वाणिज्यिक कानून) और विधि में स्नातकोत्तर (समुद्री बीमा); हार्वर्ड विश्वविद्यालय का PIL कार्यक्रम पूर्ण।",
          "पूर्व में पुसान नेशनल यूनिवर्सिटी लॉ स्कूल और बुसान कैथोलिक यूनिवर्सिटी में सहायक प्रोफ़ेसर; कोरियाई बार एसोसिएशन के निदेशक (2019–2021); स्वास्थ्य एवं कल्याण मंत्रालय की अंग प्रत्यारोपण नैतिकता समिति के सदस्य (2018–2022)।"],
    kim_name="किम ह्युन-आ (Kim Hyun-a)", kim_role="वकील",
    kim=["डोंग-ए यूनिवर्सिटी के अंतरराष्ट्रीय विधि कार्य विभाग और लॉ स्कूल से स्नातक; चौथी कोरियाई वकील परीक्षा उत्तीर्ण।",
         "बुसान आव्रजन कार्यालय की विदेशी निवासी लोकपाल परिषद की सदस्य; बुसान ज़िला न्यायालय में न्यायालय-नियुक्त बचाव वकील; ग्योंगनाम प्रांतीय पुलिस एजेंसी की पुलिस जाँच समीक्षा समिति की सदस्य।"],
    books_h="पुस्तकें", books="『직장 내 괴롭힘, 어디부터 책임인가』 (कार्यस्थल उत्पीड़न: ज़िम्मेदारी कहाँ से शुरू होती है, 2026) · 『스토킹, 어디부터 범죄인가?』 (स्टॉकिंग: अपराध कहाँ से शुरू होता है, सह-लेखन, 2026) — कोरियाई भाषा में",
    contact_h="संपर्क करें", l_tel="फ़ोन", l_email="ईमेल", l_addr="पता",
    addr="कमरा 801, 20 बॉबवन-रो (Beobwon-ro), योनजे-गु, बुसान, दक्षिण कोरिया (गोजे-दोंग, बुसान ज़िला न्यायालय के पास)",
    l_chat="चैट", kakao="KakaoTalk", naver="Naver TalkTalk", l_form="ऑनलाइन आवेदन",
    form_txt="परामर्श आवेदन फ़ॉर्म (कोरियाई पेज)",
    note="संपर्क करते समय अपनी पसंदीदा भाषा बताएँ; हम आगे की प्रक्रिया (जैसे दुभाषिया) तय करेंगे। ZOOM आदि से वीडियो परामर्श भी उपलब्ध है।",
    disc="यह पेज कोरियाई वेबसाइट का अनुवाद है। किसी अंतर की स्थिति में कोरियाई संस्करण मान्य होगा। हर मामले की प्रक्रिया अलग होती है।",
    ko="한국어", sw="भाषा")

CSS = """:root{--navy:#0f1f3a;--gold:#b08d57;--gold-dark:#8a6c3b;--ivory:#faf8f4;--line:#e4e0d6;--ink:#1b2430;--text:#364152;--muted:#5d6a7c;--orange:#ff9a3d}
*{box-sizing:border-box}body{margin:0;font-family:"Noto Sans","Noto Sans JP","Noto Sans SC","Noto Sans Devanagari","Segoe UI","Malgun Gothic",sans-serif;color:var(--ink);background:var(--ivory);line-height:1.8;font-size:17px}
a{color:inherit}.wrap{max-width:1040px;margin:0 auto;padding:0 22px}
.langbar{background:#0a1628;border-bottom:1px solid rgba(176,141,87,.35)}
.langbar .wrap{display:flex;flex-wrap:wrap;justify-content:flex-end;align-items:center;gap:8px;padding-top:7px;padding-bottom:7px}
.langbar a{color:#f2dfb4;text-decoration:none;font-size:.92rem;font-weight:600;padding:5px 13px;border:1px solid rgba(176,141,87,.6);border-radius:18px;white-space:nowrap}
.langbar a:hover,.langbar a.on{background:var(--gold);color:#0f1f3a}
header{background:var(--navy);color:#fff;position:sticky;top:0;z-index:10;border-bottom:1px solid rgba(176,141,87,.45)}
header .wrap{display:flex;align-items:center;gap:12px;padding-top:12px;padding-bottom:12px}
header img{width:36px;height:36px;border-radius:50%}header .b{font-weight:700;text-decoration:none;color:#fff;font-size:1.08rem}
header nav{margin-left:auto}header nav a{text-decoration:none;border:1px solid var(--gold);padding:6px 14px;border-radius:3px;color:#f2dfb4;font-size:.9rem;white-space:nowrap}
.hero{background:linear-gradient(135deg,#0f1f3a,#1a3258);color:#fff;padding:54px 0 46px}
.hero h1{font-size:clamp(1.6rem,3.2vw,2.3rem);margin:0 0 14px;line-height:1.35}
.hero p{color:#dfe5f0;max-width:800px;margin:0}
.btns{margin-top:22px;display:flex;flex-wrap:wrap;gap:10px}
.btn{display:inline-block;padding:12px 22px;border-radius:3px;text-decoration:none;font-weight:700}
.btn.gold{background:var(--gold-dark);color:#fff}.btn.line{border:1px solid rgba(255,255,255,.55);color:#fff}
section{padding:44px 0}section.alt{background:#fff;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
h2{color:var(--navy);font-size:1.45rem;margin:0 0 20px}
h2::after{content:"";display:block;width:40px;height:3px;background:var(--gold);margin-top:10px}
.works{display:grid;grid-template-columns:repeat(2,1fr);gap:10px 26px;padding:0;list-style:none;margin:0}
.works li{padding-left:18px;position:relative;color:var(--text)}.works li::before{content:"";position:absolute;left:0;top:.72em;width:8px;height:8px;background:var(--gold);border-radius:50%}
.areas{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}
.area{background:var(--ivory);border:1px solid var(--line);border-left:3px solid var(--gold);border-radius:4px;padding:16px 18px}
.area b{display:block;color:var(--navy);font-size:1.05rem;margin-bottom:4px}.area span{color:var(--text);font-size:.95rem}
.att{background:#fff;border:1px solid var(--line);border-top:3px solid var(--gold);border-radius:4px;padding:22px 24px;margin-bottom:16px}
.att h3{margin:0;color:var(--navy);font-size:1.25rem}.att .role{color:var(--gold-dark);font-weight:700;font-size:.92rem;margin:2px 0 10px}
.att ul{margin:0;padding-left:20px;color:var(--text)}.att li{margin:4px 0}
.books{color:var(--text);font-size:.95rem;max-width:46em}main li{max-width:46em}
.contact{background:var(--navy);color:#fff;border-radius:6px;padding:30px 32px}
.contact h2{color:#fff}.contact dl{display:grid;grid-template-columns:max-content 1fr;gap:10px 22px;margin:0}
.contact dt{color:#e9d3a6;font-weight:700}.contact dd{margin:0;color:#e6ebf4}
.contact a{color:#f2dfb4}.contact .tel{font-size:1.35rem;font-weight:700;text-decoration:none}
.contact .msg{max-width:48em;margin:0 0 20px;padding:14px 18px;background:rgba(176,141,87,.18);border-left:3px solid var(--gold);border-radius:3px;color:#fff;font-size:1rem}
.contact .note{max-width:48em;margin:20px 0 0;color:#c9d3e4;font-size:.95rem}
footer{padding:26px 0 40px;color:var(--muted);font-size:.85rem}
@media(max-width:760px){.works,.areas{grid-template-columns:1fr}.contact dl{grid-template-columns:1fr;gap:2px}.contact dd{margin-bottom:10px}.langbar .wrap{justify-content:center;gap:5px}.langbar a{font-size:.85rem;padding:5px 9px}.contact{padding:24px 20px}}
"""


def e(s):
    return html.escape(s, quote=True)


def page(code):
    t = T[code]
    langbar = "".join(
        f'<a href="{c}.html" lang="{HTML_LANG[c]}" hreflang="{HTML_LANG[c]}"{" class=\"on\" aria-current=\"page\"" if c == code else ""}>{e(n)}</a>'
        for c, n in LANGS) + f'<a href="./" lang="ko" hreflang="ko">{e(t["ko"])}</a>'
    alts = "\n".join(f'<link rel="alternate" hreflang="{HTML_LANG[c]}" href="https://buganglaw.com/{c}.html">' for c, _ in LANGS)
    alts += '\n<link rel="alternate" hreflang="ko" href="https://buganglaw.com/">\n<link rel="alternate" hreflang="x-default" href="https://buganglaw.com/">'
    intl = "".join(f"<li>{e(x)}</li>" for x in t["intl"])
    areas = "".join(f'<div class="area"><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in t["areas"])
    park = "".join(f"<li>{e(x)}</li>" for x in t["park"])
    kim = "".join(f"<li>{e(x)}</li>" for x in t["kim"])
    email_row = f'<dt>{e(t["l_email"])}</dt><dd><a href="mailto:{e(EMAIL)}">{e(EMAIL)}</a></dd>' if EMAIL else ""
    fb_row = f'<dt>{e(t["l_fb"])}</dt><dd><a href="{e(FACEBOOK)}" target="_blank" rel="noopener">{e(FACEBOOK.split("//")[-1])}</a></dd>' if FACEBOOK else ""
    msg_box = f'<p class="msg">✉ {e(t["msg"])}</p>' if (EMAIL or FACEBOOK) else ""
    ld = {"@context": "https://schema.org", "@type": "LegalService", "name": t["office"],
          "url": f"https://buganglaw.com/{code}.html", "telephone": TEL1, "inLanguage": HTML_LANG[code],
          "address": {"@type": "PostalAddress", "streetAddress": "20 Beobwon-ro, Room 801", "addressLocality": "Yeonje-gu",
                      "addressRegion": "Busan", "addressCountry": "KR"}}
    if EMAIL:
        ld["email"] = EMAIL
    return f"""<!DOCTYPE html>
<html lang="{HTML_LANG[code]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t["title"])}</title>
<meta name="description" content="{e(t["desc"])}">
<link rel="canonical" href="https://buganglaw.com/{code}.html">
{alts}
<meta property="og:type" content="website"><meta property="og:title" content="{e(t["title"])}"><meta property="og:description" content="{e(t["desc"])}">
<link rel="icon" type="image/png" href="assets/favicon_G.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>
{CSS}</style>
</head>
<body>
<div class="langbar" aria-label="{e(t["sw"])}"><div class="wrap">{langbar}</div></div>
<header><div class="wrap"><img src="assets/emblem_G.png" alt=""><a class="b" href="{code}.html">{e(t["office"])}</a>
<nav><a href="#contact">{e(t["contact_h"])}</a></nav></div></header>

<div class="hero"><div class="wrap">
<h1>{e(t["h1"])}</h1>
<p>{e(t["lead"])}</p>
<div class="btns"><a class="btn gold" href="tel:{TEL1.replace('-', '')}">{e(t["btn_call"])}</a><a class="btn line" href="{FORM.replace('?type=', f'?lang={code}&type=')}">{e(t["btn_form"])}</a><a class="btn line" href="{KAKAO}" target="_blank" rel="noopener">{e(t["kakao"])}</a></div>
</div></div>

<section><div class="wrap"><h2>{e(t["intl_h"])}</h2><ul class="works">{intl}</ul></div></section>

<section class="alt"><div class="wrap"><h2>{e(t["areas_h"])}</h2><div class="areas">{areas}</div></div></section>

<section><div class="wrap"><h2>{e(t["att_h"])}</h2>
<div class="att"><h3>{e(t["park_name"])}</h3><p class="role">{e(t["park_role"])}</p><ul>{park}</ul></div>
<div class="att"><h3>{e(t["kim_name"])}</h3><p class="role">{e(t["kim_role"])}</p><ul>{kim}</ul></div>
<p class="books"><b>{e(t["books_h"])}</b> · {e(t["books"])}</p>
</div></section>

<section id="contact"><div class="wrap"><div class="contact">
<h2>{e(t["contact_h"])}</h2>
{msg_box}<dl>
<dt>{e(t["l_tel"])}</dt><dd><a class="tel" href="tel:{TEL1.replace('-', '')}">{TEL1}</a> · <a class="tel" href="tel:{TEL2.replace('-', '')}">{TEL2}</a></dd>
{email_row}{fb_row}<dt>{e(t["l_addr"])}</dt><dd>{e(t["addr"])}</dd>
<dt>{e(t["l_chat"])}</dt><dd><a href="{KAKAO}" target="_blank" rel="noopener">{e(t["kakao"])}</a> · <a href="{NAVER}" target="_blank" rel="noopener">{e(t["naver"])}</a></dd>
<dt>{e(t["l_form"])}</dt><dd><a href="{FORM.replace('?type=', f'?lang={code}&type=')}">{e(t["form_txt"])}</a></dd>
</dl>
<p class="note">{e(t["note"])}</p>
</div></div></section>

<footer><div class="wrap">{e(t["disc"])}<br>© 법률사무소 부강(阜江) · Bugang Law Office · <a href="./">buganglaw.com</a> · <a href="privacy.html">개인정보처리방침</a></div></footer>
</body>
</html>
"""


if __name__ == "__main__":
    for c, _ in LANGS:
        (ROOT / f"{c}.html").write_text(page(c), encoding="utf-8", newline="\n")
        print("wrote", c)
