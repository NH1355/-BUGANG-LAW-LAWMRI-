#!/usr/bin/env python3
"""분야별 단독 페이지(PAGES 목록 전부)를 만든다. 실행: python scripts/make_area_pages.py <사이트 폴더>"""
import html, json, sys
from pathlib import Path
from urllib.parse import quote

SITE = "https://buganglaw.com/"
ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")

PAGES = [
 dict(slug="medical", short="의료", title="부산 의료소송·의료분쟁 변호사", form="의료·보건", kw="의료사고",
  lead="의료사고·의료과실 손해배상, 의료분쟁조정중재원 조정·중재, 의료인·병원의 행정처분과 의료형사 사건을 진료기록과 감정, 판결 원문을 근거로 대응합니다.",
  works=["의료사고 손해배상(진단 지연·수술·분만·마취·낙상 등)","한국의료분쟁조정중재원 조정·중재 대리","진료기록감정·신체감정 대응","의료인 면허정지·업무정지·과징금 등 행정처분 대응","의료법 위반·업무상과실치사상 등 의료형사","병원·의원 자문(의료광고·환자 분쟁 예방)"],
  steps=["진료기록 사본 확보, 진료 경과를 날짜별로 정리","쟁점(과실·인과관계·설명의무) 검토","진료기록감정 등 의료감정 신청·검토","의료분쟁조정중재원 조정·중재 또는 손해배상 소송", "의료인·병원: 의료법 위반 형사사건·행정처분(면허·업무정지·과징금) 대응"],
  faq=[("진료기록은 어떻게 받을 수 있나요?","환자 본인(또는 법이 정한 가족·대리인)은 병원에 진료기록 열람과 사본 발급을 요청할 수 있습니다. 먼저 기록을 확보한 뒤 경과를 정리하는 것이 출발점입니다. 진료비, 간병(개호)비, 보조구 구입비, 기저귀 구입비 등 부대비용 영수증도 모아 두시고, 옮긴 병원의 진단서나 후유장해진단서, 향후치료비 추정서가 있으면 상담에 도움이 됩니다. 가족이 직접 간병하는 경우에는 간병 일지도 도움이 됩니다. 녹취록이나 CCTV 영상도 중요한 자료이니 확보해 두십시오."),
       ("소송 전에 조정 절차를 거칠 수 있나요?","한국의료분쟁조정중재원에 조정·중재를 신청할 수 있습니다. 사안에 따라 조정과 소송 중 어느 쪽이 나은지 먼저 검토합니다."),
       ("의료사고 손해배상 청구에도 기한이 있나요?","손해와 가해자를 안 날부터 3년, 불법행위가 있은 날부터 10년이 지나면 청구권이 시효로 소멸할 수 있습니다. 시점을 놓치지 않도록 일찍 상담하시기 바랍니다.")]),
 dict(slug="insurance", short="보험", title="부산 보험금 분쟁 변호사", form="보험", kw="보험금",
  lead="실손·암·상해·생명보험금 지급 거절, 고지의무 위반 해지, 자동차보험, 해상보험 분쟁을 약관과 판례를 근거로 대응합니다.",
  works=["보험금 지급 거절·삭감 분쟁(실손·암·상해·생명)","고지의무 위반을 이유로 한 계약 해지 다툼","자살·면책 조항 분쟁","자동차보험 손해배상","해상보험·적하보험 분쟁","보험사기 의심·부당이득 반환 청구 대응"],
  steps=["거절·삭감 사유를 서면으로 확인","약관·고지의무·면책 조항과 의료기록 검토","금융감독원 분쟁조정 등 소송 외 절차 검토","보험금 청구 소송"],
  faq=[("보험사가 지급을 거절하면 바로 소송해야 하나요?","먼저 거절 사유를 서면으로 받아 약관과 맞는지 확인합니다. 금융감독원 분쟁조정처럼 소송 외 절차도 있습니다."),
       ("보험금 청구에도 기한이 있나요?","보험금 청구권은 3년이 지나면 시효로 소멸할 수 있습니다. 거절 통지를 받았다면 기간부터 확인하십시오."),
       ("고지의무 위반이라며 계약을 해지하겠다고 합니다.","해지가 가능한 기간과 사유는 상법과 약관에 정해져 있고, 고지하지 않은 사실과 보험사고 사이의 관계도 따져야 합니다. 통지서와 청약서를 함께 보여 주십시오.")]),
 dict(slug="stalking", short="스토킹·강제추행", title="부산 스토킹·강제추행 변호사", form="스토킹·강제추행", kw="스토킹",
  lead="스토킹 범죄와 강제추행 등 성범죄 사건에서 피해자 측 사건과 피의자 측 사건을 각각 맡습니다(한 사건에서 양쪽을 함께 대리하지 않습니다). 신고 직후 보호조치부터 수사, 재판까지 기록과 판례를 근거로 대응합니다.",
  works=["스토킹 범죄 고소·피해자 대리","긴급응급조치·잠정조치 신청과 대응","강제추행 등 성범죄 피해자 대리","피의자 조사 동행과 무혐의·불송치 의견","형사재판 변론(무죄·양형)","관련 손해배상 청구"],
  steps=["신고·보호조치(긴급응급조치·잠정조치) 대응","경찰 조사 준비와 변호인 참여","검찰 처분 단계 의견서 제출","형사재판 변론"],
  faq=[("경찰 출석 요구를 받았는데 혼자 가도 되나요?","조사에서 한 진술은 이후 절차에서 그대로 쓰입니다. 출석 전에 사실관계와 자료를 점검하는 편이 안전하며, 피의자 조사에는 변호인이 참여할 수 있습니다. 고소·고발을 당하셨다면 경찰서 종합민원실이나 인터넷 정보공개포털(open.go.kr)에서 정보공개를 신청해 고소장·고발장을 받아 본 뒤 상담하시면 도움이 됩니다(일부 내용은 가려진 채 공개될 수 있습니다)."),
       ("피해자인데 가해자의 접근을 막을 방법이 있나요?","스토킹처벌법에 따라 경찰의 긴급응급조치와 법원의 잠정조치(접근금지 등)를 요청할 수 있습니다. 신고 기록과 증거를 함께 정리해 두십시오."),
       ("어떤 증거를 모아야 하나요?","문자·메신저·통화 기록, 방문 시각을 알 수 있는 자료, 주변 사람의 진술 등입니다. 원본을 지우지 말고 캡처와 함께 보관하십시오.")]),
 dict(slug="traffic", short="음주운전·교통사고", title="부산 음주운전·교통사고·무면허 변호사", form="음주운전·교통사고·무면허", kw="음주운전",
  lead="음주운전·무면허운전·교통사고 형사사건과 면허 취소·정지 처분 불복, 교통사고 손해배상을 함께 검토합니다.",
  works=["음주운전·음주측정 거부 형사사건","무면허운전 형사사건","교통사고 치상·치사 형사사건","운전면허 취소·정지 처분 행정심판·소송","교통사고 손해배상·보험 분쟁"],
  steps=["사고 직후 대응과 자료(블랙박스·측정 결과) 확보","경찰 조사 준비","면허 처분 불복(행정심판·행정소송) 검토","형사재판 양형 자료 준비"],
  faq=[("면허 취소 처분을 다툴 수 있나요?","행정심판이나 행정소송으로 다툴 수 있습니다. 처분이 있음을 안 날부터 90일 안에 제기해야 하므로 통지서를 받으면 바로 상담하십시오."),
       ("처음 적발되었는데 어떤 처벌을 받나요?","혈중알코올농도, 사고 여부, 전력 등에 따라 형량이 달라집니다. 측정 결과와 사건 경위를 보고 판단합니다."),
       ("교통사고 피해자인데 형사와 손해배상을 함께 진행할 수 있나요?","형사 절차와 별도로 손해배상을 청구할 수 있고, 보험사와의 합의 금액도 검토할 수 있습니다.")]),
 dict(slug="industrial", short="산재·중대재해", title="부산 산재·중대재해 변호사", form="중대재해·산재", kw="산재",
  lead="업무상 재해 승인 신청과 불승인 불복, 공무상 재해, 중대재해처벌법 수사·재판을 판례와 의학 자료를 근거로 대응합니다.",
  works=["산재 요양급여·유족급여 신청","불승인 처분 심사·재심사 청구와 행정소송","공무원 공무상 재해·국가유공자","중대재해처벌법·산업안전보건법 수사·재판 대응","사업장 안전보건 자문"],
  steps=["재해 경위·업무 내용·의학 자료 정리","근로복지공단 산재 신청","불승인 시 심사(90일 이내)·재심사 청구","행정소송"],
  faq=[("산재 불승인 결정을 받았습니다. 어떻게 다투나요?","결정이 있음을 안 날부터 90일 안에 근로복지공단에 심사청구를 할 수 있고, 이후 재심사청구나 행정소송으로 다툴 수 있습니다."),
       ("업무 스트레스로 인한 질병도 산재가 되나요?","업무와 질병 사이의 상당인과관계가 인정되면 산재가 될 수 있습니다. 업무량·근무시간·사건 경위를 기록으로 정리하는 것이 중요합니다."),
       ("회사 대표가 중대재해처벌법으로 조사를 받게 되었습니다.","안전보건 확보의무 이행 자료를 정리하고, 노동청·경찰·검찰 조사 단계부터 대응하는 것이 중요합니다.")]),
 dict(slug="labor", short="직장 내 괴롭힘·해고", title="부산 직장 내 괴롭힘·부당해고 변호사", form="노동(직장 내 괴롭힘·해고)", kw="직장 내 괴롭힘",
  lead="직장 내 괴롭힘 신고와 조사, 부당해고·징계 구제신청, 임금·퇴직금 분쟁을 근로자와 사용자 각각의 입장에서 검토합니다.",
  works=["직장 내 괴롭힘 신고·조사 대응(근로자·회사)","부당해고·부당징계 구제신청","노동위원회 심문 대리","임금·퇴직금 청구","취업규칙·징계 절차 자문"],
  steps=["사실관계와 증거(메시지·녹음·인사 기록) 정리","회사 신고·조사 절차 대응","노동위원회 구제신청(해고 등이 있은 날부터 3개월 이내)","중앙노동위원회 재심·행정소송"],
  faq=[("부당해고 구제신청에 기한이 있나요?","해고 등이 있은 날부터 3개월 안에 노동위원회에 구제신청을 해야 합니다. 기간이 지나면 구제신청을 할 수 없으니 서둘러 주십시오."),
       ("직장 내 괴롭힘을 신고하면 불이익을 받지 않나요?","근로기준법은 신고자와 피해 근로자에게 해고 등 불리한 처우를 금지합니다. 신고 전후의 기록을 남겨 두십시오."),
       ("회사인데 괴롭힘 신고가 들어왔습니다. 무엇부터 해야 하나요?","지체 없이 객관적인 조사를 하고, 조사 기간 동안 피해 근로자 보호 조치를 해야 합니다. 조사 절차와 결과 보고서를 함께 검토합니다.")]),
 dict(slug="civil", short="손해배상·민사", title="부산 손해배상·민사소송 변호사", form="손해배상·민사", kw="손해배상",
  lead="사고·불법행위 손해배상, 전세사기·임대차 보증금, 부동산, 제조물책임, 전문가 책임 사건을 증거와 판례를 근거로 대응합니다.",
  works=["손해배상 청구·방어(사고·불법행위·계약 위반)","전세사기·임대차 보증금 반환, 임차권등기명령","부동산 매매·명도 분쟁","제조물책임·집단소송","전문가(의사·세무사·건축사 등) 책임 분쟁","지급명령·조정·가압류 등 보전처분과 강제집행"],
  steps=["사실관계와 증거(계약서·영수증·문자) 정리","내용증명 등 사전 청구와 협상","조정·지급명령 또는 본안 소송(필요하면 가압류 먼저)","판결 후 강제집행"],
  faq=[("손해배상 청구에 기한이 있나요?","불법행위 손해배상은 손해와 가해자를 안 날부터 3년, 불법행위가 있은 날부터 10년이 지나면 시효로 소멸할 수 있습니다. 계약에 따른 청구는 기간이 다를 수 있으니 확인이 필요합니다."),
       ("전세 보증금을 돌려받지 못하고 이사를 가야 합니다.","이사 전에 임차권등기명령을 신청해 두면 대항력과 우선변제권을 지키면서 이사할 수 있습니다. 계약서와 확정일자, 전입 기록을 준비해 주십시오."),
       ("소송 전에 상대방 재산을 묶어 둘 수 있나요?","가압류·가처분 같은 보전처분으로 재산 처분을 미리 막을 수 있습니다. 소송 결과를 실제로 받으려면 초기에 검토하는 것이 중요합니다.")]),
 dict(slug="criminal", short="형사", title="부산 형사사건 변호사", form="형사", kw="형사",
  lead="경찰·검찰 수사 단계 대응부터 형사재판 변론까지, 기록과 판례를 근거로 무죄·무혐의·불송치와 합리적인 양형을 다툽니다.",
  works=["경찰·검찰 조사 동행과 진술 준비","고소·고발 사건 대응(피의자·고소인)","구속영장실질심사·보석","무죄·무혐의·불송치 의견서","형사재판 변론(사실 다툼·양형)","항소·상고"],
  steps=["고소장 등 정보공개 신청, 사실관계 정리","경찰 조사 준비와 변호인 참여","검찰 단계 의견서 제출","형사재판 변론"],
  faq=[("경찰에서 출석 요구를 받았는데 혼자 가도 되나요?","조사에서 한 진술은 이후 절차에서 그대로 쓰입니다. 출석 전에 사실관계와 자료를 점검하는 편이 안전하며, 피의자 조사에는 변호인이 참여할 수 있습니다. 고소·고발을 당하셨다면 경찰서 종합민원실이나 인터넷 정보공개포털(open.go.kr)에서 정보공개를 신청해 고소장·고발장을 받아 본 뒤 상담하시면 도움이 됩니다(일부 내용은 가려진 채 공개될 수 있습니다)."),
       ("불송치·무혐의는 어떻게 받을 수 있나요?","혐의를 뒷받침하는 증거의 빈틈과 반대 증거를 정리해 수사 단계에서 의견서로 제출합니다. 초기 진술이 결론에 큰 영향을 줍니다."),
       ("구속영장이 청구되면 어떻게 하나요?","영장실질심사에서 도주·증거인멸 우려가 없다는 점을 자료로 소명합니다. 가족·직장 관계, 주거 등 자료를 미리 준비해 주십시오.")]),
 dict(slug="family", short="이혼·재산분할·상속", title="부산 이혼·재산분할·상속 변호사", form="이혼·재산분할·상속", kw="이혼",
  lead="협의·재판 이혼과 위자료, 재산분할, 양육권·양육비, 상속재산분할·유류분·상속포기 사건을 기록과 판례를 근거로 대응합니다.",
  works=["협의이혼·재판상 이혼","위자료·재산분할 청구","친권·양육권·양육비·면접교섭","상속재산분할","유류분 반환 청구","상속포기·한정승인"],
  steps=["혼인·재산 관계 자료 정리(등기·금융·급여)","조정 신청 또는 소 제기(필요하면 보전처분)","가정법원 조정·재판","판결·조정 후 이행 확보"],
  faq=[("이혼한 뒤에도 재산분할을 청구할 수 있나요?","재산분할 청구권은 이혼한 날부터 2년 안에 행사해야 합니다. 기간이 지나면 청구할 수 없으니 서둘러 주십시오."),
       ("부모님 상속에서 제 몫이 거의 없습니다.","유류분 반환을 청구할 수 있는지 검토합니다. 반환 대상 증여·유증을 안 날부터 1년, 상속이 시작된 때부터 10년 안에 청구해야 합니다."),
       ("돌아가신 분의 빚이 더 많은 것 같습니다.","상속이 시작된 것을 안 날부터 3개월 안에 상속포기나 한정승인을 할 수 있습니다. 기간을 넘기면 빚까지 상속될 수 있으니 바로 상담하십시오.")]),
 dict(slug="intl", short="국제·출입국·외국인", title="부산 외국인·출입국·국제분쟁 변호사", form="국제·출입국·외국인", kw="외국인",
  lead="한국에 거주하거나 한국에서 사건이 생긴 외국인과 해외 관련 분쟁을 돕습니다. 외국인 형사사건, 체류·출입국 불이익 처분, 외국인 의료사고·보험금·손해배상, 해상보험·국제 거래 분쟁을 다룹니다.",
  works=["외국인 형사 사건(수사·재판) 대응","체류·출입국 관련 불이익 처분 대응","외국인 의료사고·보험금·손해배상","해상보험·국제 거래 분쟁"],
  steps=["사건 경위와 체류 자격·서류 정리","수사·행정 절차 대응(필요한 경우 통역 협의)","처분 불복(이의신청·행정심판·행정소송) 또는 소송","결과에 따른 체류·후속 절차 검토"],
  faq=[("한국어를 잘 못해도 상담할 수 있나요?","상담 신청서에 편한 언어를 적어 주시면 진행 방법(통역 등)을 함께 정합니다. 전화와 ZOOM 등 화상 상담도 가능합니다."),
       ("형사 처벌을 받으면 체류에 영향이 있나요?","형사 처분의 종류와 정도에 따라 체류 자격 연장이나 출국 조치에 영향이 있을 수 있습니다. 형사 절차 단계부터 체류 문제를 함께 검토해야 합니다."),
       ("외국인도 한국 병원 의료사고로 손해배상을 청구할 수 있나요?","국적과 관계없이 청구할 수 있습니다. 진료기록 사본과 진료비 영수증을 먼저 확보해 두십시오.")],
  ml=True),
]

ML = """<section id="languages"><div class="wrap"><h2>Other languages</h2>
<div class="ml">
<div lang="en" id="en"><h3>English</h3><p>Bugang Law Office in Busan, Korea, helps foreign residents and people involved in cases in Korea: criminal investigations and trials, immigration and stay-permit disadvantages, medical malpractice, insurance claims and damages, and marine insurance or international trade disputes. Please call +82-51-507-3353 or use the online consultation form. Tell us your preferred language when you apply, and we will arrange how to proceed (for example, an interpreter). Video consultations (e.g., ZOOM) are available.</p><p style="margin-top:10px"><a href="en.html" style="color:var(--gold-dark);font-weight:700">Full English page →</a></p><p><a class="btn gold" href="./?lang=en&type=%EA%B5%AD%EC%A0%9C%C2%B7%EC%B6%9C%EC%9E%85%EA%B5%AD%C2%B7%EC%99%B8%EA%B5%AD%EC%9D%B8#apply">Online consultation form (English) →</a></p></div>
<div lang="zh-Hans" id="zh"><h3>中文</h3><p>韩国釜山的法律事务所阜江（Bugang）为在韩国居住或在韩国遇到案件的外国人提供帮助，包括刑事侦查与审判、出入境及滞留不利处分、医疗事故、保险金与损害赔偿，以及海上保险和国际交易纠纷。请致电 +82-51-507-3353 或通过网上咨询申请。申请时请写明您希望使用的语言，我们会商定沟通方式（如翻译）。也可通过 ZOOM 等进行视频咨询。</p><p style="margin-top:10px"><a href="zh.html" style="color:var(--gold-dark);font-weight:700">中文完整页面 →</a></p><p><a class="btn gold" href="./?lang=zh&type=%EA%B5%AD%EC%A0%9C%C2%B7%EC%B6%9C%EC%9E%85%EA%B5%AD%C2%B7%EC%99%B8%EA%B5%AD%EC%9D%B8#apply">在线咨询申请（中文）→</a></p></div>
<div lang="vi" id="vi"><h3>Tiếng Việt</h3><p>Văn phòng Luật Bugang tại Busan, Hàn Quốc hỗ trợ người nước ngoài sinh sống tại Hàn Quốc hoặc có vụ việc tại Hàn Quốc: điều tra và xét xử hình sự, các quyết định bất lợi về cư trú và xuất nhập cảnh, sự cố y tế, tiền bảo hiểm và bồi thường thiệt hại, tranh chấp bảo hiểm hàng hải và thương mại quốc tế. Vui lòng gọi +82-51-507-3353 hoặc gửi đơn tư vấn trực tuyến. Hãy ghi ngôn ngữ bạn muốn sử dụng khi đăng ký, chúng tôi sẽ thống nhất cách thức (ví dụ: phiên dịch). Có thể tư vấn qua video (ZOOM).</p><p style="margin-top:10px"><a href="vi.html" style="color:var(--gold-dark);font-weight:700">Xem trang tiếng Việt đầy đủ →</a></p><p><a class="btn gold" href="./?lang=vi&type=%EA%B5%AD%EC%A0%9C%C2%B7%EC%B6%9C%EC%9E%85%EA%B5%AD%C2%B7%EC%99%B8%EA%B5%AD%EC%9D%B8#apply">Đăng ký tư vấn trực tuyến (Tiếng Việt) →</a></p></div>
<div lang="ja" id="ja"><h3>日本語</h3><p>韓国・釜山の法律事務所阜江（プガン）は、韓国に住む外国人や韓国で事件に関わった方を支援しています。刑事事件の捜査・裁判、在留・出入国に関する不利益処分、医療事故、保険金・損害賠償、海上保険・国際取引の紛争を扱います。お電話（+82-51-507-3353）またはオンライン相談フォームからご連絡ください。お申し込みの際にご希望の言語をお書きいただければ、通訳など進め方をご相談します。ZOOM等によるビデオ相談も可能です。</p><p style="margin-top:10px"><a href="ja.html" style="color:var(--gold-dark);font-weight:700">日本語ページ全文 →</a></p><p><a class="btn gold" href="./?lang=ja&type=%EA%B5%AD%EC%A0%9C%C2%B7%EC%B6%9C%EC%9E%85%EA%B5%AD%C2%B7%EC%99%B8%EA%B5%AD%EC%9D%B8#apply">オンライン相談申込（日本語）→</a></p></div>
<div lang="hi" id="hi"><h3>हिन्दी</h3><p>दक्षिण कोरिया के बुसान में स्थित बुगांग लॉ ऑफ़िस कोरिया में रहने वाले या कोरिया में किसी मामले से जुड़े विदेशियों की सहायता करता है: आपराधिक जाँच और मुक़दमे, आव्रजन व निवास संबंधी प्रतिकूल निर्णय, चिकित्सा दुर्घटना, बीमा दावे और क्षतिपूर्ति, तथा समुद्री बीमा और अंतरराष्ट्रीय व्यापार विवाद। कृपया +82-51-507-3353 पर कॉल करें या ऑनलाइन परामर्श फ़ॉर्म भरें। आवेदन करते समय अपनी पसंदीदा भाषा लिखें, हम आगे की प्रक्रिया (जैसे दुभाषिया) तय करेंगे। ZOOM आदि से वीडियो परामर्श भी उपलब्ध है।</p><p style="margin-top:10px"><a href="hi.html" style="color:var(--gold-dark);font-weight:700">पूरा हिन्दी पेज देखें →</a></p><p><a class="btn gold" href="./?lang=hi&type=%EA%B5%AD%EC%A0%9C%C2%B7%EC%B6%9C%EC%9E%85%EA%B5%AD%C2%B7%EC%99%B8%EA%B5%AD%EC%9D%B8#apply">ऑनलाइन परामर्श अनुरोध (हिन्दी) →</a></p></div>
</div></div></section>
"""

CSS = """
:root{--navy:#0f1f3a;--gold:#b08d57;--gold-dark:#8a6c3b;--ivory:#faf8f4;--line:#e4e0d6;--ink:#1b2430;--text:#364152;--muted:#5d6a7c;--orange:#ff9a3d;
--serif:"Noto Serif KR","Nanum Myeongjo","Batang",serif;--sans:"Pretendard","Noto Sans KR","Malgun Gothic",sans-serif}
*{box-sizing:border-box}body{margin:0;font-family:var(--sans);color:var(--ink);background:var(--ivory);line-height:1.8;font-size:17px}
a{color:inherit}.wrap{max-width:1040px;margin:0 auto;padding:0 22px}
header{background:var(--navy);color:#fff;position:sticky;top:0;z-index:10;border-bottom:1px solid rgba(176,141,87,.45)}
header .wrap{display:flex;align-items:center;gap:12px;padding-top:12px;padding-bottom:12px}
header img{width:36px;height:36px;border-radius:50%}header .b{font-family:var(--serif);font-weight:700;text-decoration:none;color:#fff}
header .b span{color:var(--orange)}header nav{margin-left:auto;display:flex;gap:14px;font-size:.9rem}
header nav a{text-decoration:none;color:#d6dded}header nav a.cta{border:1px solid var(--gold);padding:6px 14px;border-radius:3px;color:#f2dfb4}
.hero{background:linear-gradient(135deg,#0f1f3a,#1a3258);color:#fff;padding:56px 0 46px}
.hero .crumb{font-size:.85rem;color:#b9c4d8}.hero .crumb a{text-decoration:none}
.hero h1{font-family:var(--serif);font-size:clamp(1.6rem,3vw,2.3rem);margin:10px 0 14px}
.hero p{color:#dfe5f0;max-width:760px;margin:0}
.hero .btns{margin-top:22px;display:flex;flex-wrap:wrap;gap:10px}
.btn{display:inline-block;padding:12px 22px;border-radius:3px;text-decoration:none;font-weight:700}
.btn.gold{background:var(--gold-dark);color:#fff}.btn.line{border:1px solid rgba(255,255,255,.5);color:#fff}
section{padding:46px 0}section.alt{background:#fff;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
h2{font-family:var(--serif);color:var(--navy);font-size:1.45rem;margin:0 0 18px}
h2::after{content:"";display:block;width:40px;height:3px;background:var(--gold);margin-top:10px}
.works{display:grid;grid-template-columns:repeat(2,1fr);gap:10px 22px;padding:0;list-style:none;margin:0}
.works li{padding-left:16px;position:relative;color:var(--text)}.works li::before{content:"";position:absolute;left:0;top:.75em;width:7px;height:7px;background:var(--gold);border-radius:50%}
.steps{counter-reset:s;display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px;padding:0;list-style:none;margin:0}
.steps li{counter-increment:s;background:var(--ivory);border:1px solid var(--line);border-top:3px solid var(--gold);border-radius:4px;padding:16px;font-size:.93rem}
.steps li::before{content:counter(s);display:block;font-family:var(--serif);font-weight:700;color:var(--gold-dark);font-size:1.3rem}
.qa{background:#fff;border:1px solid var(--line);border-radius:4px;margin-bottom:10px;padding:0 18px}
.qa summary{cursor:pointer;padding:15px 0;font-weight:700;color:var(--navy)}.qa p{max-width:48em;margin:0 0 16px;color:var(--text);font-size:.95rem}
.links a{display:inline-block;margin:6px 12px 6px 0;color:var(--gold-dark);font-weight:700}
.newb{display:inline-block;margin-left:6px;padding:0 6px;border-radius:3px;background:#c8321a;color:#fff;font-size:.8rem;font-weight:800;line-height:1.6;vertical-align:middle}
.aposts{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.apost{display:block;background:var(--ivory);border:1px solid var(--line);border-left:3px solid var(--gold);border-radius:4px;padding:16px;text-decoration:none}
.apost .tag{font-size:.82rem;font-weight:700;color:var(--gold-dark)}.apost b{display:block;font-family:var(--serif);color:var(--navy);margin:6px 0;line-height:1.5}
.apost small{display:block;color:var(--muted);font-size:.85rem}.apost .d{margin-top:6px;color:var(--gold-dark)}
.apost b{font-size:.95rem;display:-webkit-box!important;-webkit-box-orient:vertical;-webkit-line-clamp:4;overflow:hidden;min-height:3em}.apost small:not(.d){font-size:.85rem;display:-webkit-box!important;-webkit-box-orient:vertical;-webkit-line-clamp:3;overflow:hidden;min-height:4.8em}.aposts{align-items:stretch}.apost{display:flex!important;flex-direction:column}.apost .d{margin-top:auto!important}
@media(max-width:800px){.aposts{grid-template-columns:1fr}}
.cta-box{background:var(--navy);color:#fff;border-radius:6px;padding:30px;text-align:center}
.cta-box p{color:#dfe5f0}.cta-box .tel{font-family:var(--serif);font-size:1.6rem;color:#f2dfb4;text-decoration:none}
.ml{display:grid;grid-template-columns:1fr 1fr;gap:16px}.ml>div{background:#fff;border:1px solid var(--line);border-radius:4px;padding:18px}.ml h3{margin:0 0 8px;color:var(--navy)}.ml p{margin:0;font-size:.95rem;color:var(--text)}
@media(max-width:800px){.ml{grid-template-columns:1fr}}
.others a{display:inline-block;margin:4px 6px;padding:6px 12px;border:1px solid var(--line);border-radius:20px;background:#fff;text-decoration:none;font-size:.9rem}
footer{background:#0a1528;color:#9aa6bb;font-size:.85rem;padding:26px 0}
@media(max-width:800px){.works{grid-template-columns:1fr}.steps{grid-template-columns:1fr 1fr}header nav a:not(.cta){display:none}}
.mbar{display:none}@media(max-width:800px){body{padding-bottom:58px}.mbar{display:grid;grid-template-columns:repeat(3,1fr);position:fixed;left:0;right:0;bottom:0;z-index:40;background:#0a1528}.mbar a{color:#fff;text-decoration:none;text-align:center;padding:15px 4px;font-size:.92rem;font-weight:600}.mbar a+a{border-left:1px solid rgba(255,255,255,.14)}.mbar a.call{background:#8a6c3b}}
"""


def page(p):
    e = html.escape
    others = "".join(f'<a href="{q["slug"]}.html">{e(q["short"])}</a>' for q in PAGES if q is not p)
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faq"]]}
    svc_ld = {"@context": "https://schema.org", "@type": "LegalService", "name": "법률사무소 부강 — " + p["short"],
              "url": SITE + p["slug"] + ".html", "telephone": "+82-51-507-3353", "areaServed": "부산광역시",
              "address": {"@type": "PostalAddress", "streetAddress": "법원로 20, 801호", "addressLocality": "연제구", "addressRegion": "부산", "addressCountry": "KR"},
              "provider": {"@type": "Person", "name": "박행남", "jobTitle": "변호사"}}
    kwq = quote(p["kw"])
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(p['title'])} | 법률사무소 부강(阜江)</title>
<meta name="description" content="{e(p['lead'])}">
<link rel="canonical" href="{SITE}{p['slug']}.html">
<meta property="og:type" content="website"><meta property="og:title" content="{e(p['title'])} | 법률사무소 부강">
<meta property="og:description" content="{e(p['lead'])}"><meta property="og:image" content="{SITE}assets/logo_G.jpg">
<link rel="icon" type="image/png" href="assets/favicon_G.png">
<script type="application/ld+json">{json.dumps(svc_ld, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>
<style>{CSS}</style>
</head>
<body>
<header><div class="wrap"><img src="assets/emblem_G.png" alt=""><a class="b" href="./">법률사무소 부강<span>(阜江)</span></a>
<nav><a href="./#areas">업무분야</a><a href="./#results">승소사례</a><a href="./#profile">변호사 소개</a><a class="cta" href="./?type={quote(p['form'])}#apply">상담 신청</a></nav></div></header>

<div class="hero"><div class="wrap">
  <p class="crumb"><a href="./">홈</a> › 업무분야 › {e(p['short'])}{' · <a href="#en">English</a> · <a href="#zh">中文</a> · <a href="#vi">Tiếng Việt</a> · <a href="#ja">日本語</a> · <a href="#hi">हिन्दी</a>' if p.get("ml") else ""}</p>
  <h1>{e(p['title'])}</h1>
  <p>{e(p['lead'])}</p>
  <div class="btns"><a class="btn gold" href="./?type={quote(p['form'])}#apply">온라인 상담신청</a><a class="btn line" href="tel:0515073353">051-507-3353</a></div>
</div></div>

{ML if p.get("ml") else ""}<section><div class="wrap"><h2>주요 업무</h2><ul class="works">{''.join(f'<li>{e(w)}</li>' for w in p['works'])}</ul></div></section>

<section class="alt"><div class="wrap"><h2>대응 순서</h2><ol class="steps">{''.join(f'<li>{e(s)}</li>' for s in p['steps'])}</ol>
<p style="color:var(--muted);font-size:.88rem;margin-top:14px">사건마다 필요한 절차와 순서는 달라질 수 있습니다.</p></div></section>

<section><div class="wrap"><h2>자주 묻는 질문</h2>{''.join(f'<details class="qa"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in p['faq'])}</div></section>

<!-- AREA_NOTES:START --><!-- AREA_NOTES:END -->
<section class="alt"><div class="wrap"><h2>이 분야 최신 글</h2>
<div class="aposts" id="aposts" data-area="{p['slug']}"><p style="color:var(--muted)">불러오는 중입니다…</p></div>
<p class="links" style="margin-top:16px">
<a href="https://blog.naver.com/PostSearchList.naver?blogId=dearhn&amp;searchText={kwq}" target="_blank" rel="noopener">네이버 블로그 「{e(p['kw'])}」 글 보기 →</a>
<a href="https://lawmri.blogspot.com/search?q={kwq}" target="_blank" rel="noopener">구글 블로그 판례 해설 보기 →</a>
<a href="./#results">주요 위임사건 결과 →</a></p></div></section>

<section><div class="wrap"><div class="cta-box">
<h2 style="color:#fff">상담 안내</h2>
<p>변호사가 기록을 검토한 뒤 상담합니다. 방문이 어려우시면 ZOOM 등 화상 상담도 가능합니다.</p>
<p><a class="tel" href="tel:0515073353">051-507-3353</a> · <a class="tel" href="tel:0515073354">3354</a></p>
<p><a class="btn gold" href="./?type={quote(p['form'])}#apply">온라인 상담신청</a></p>
</div>
<p class="others" style="margin-top:22px">다른 분야: {others}</p></div></section>

<footer><div class="wrap">법률사무소 부강(阜江) · 대표변호사 박행남 · 부산 연제구 법원로 20, 801호(거제동, 로제스티빌딩) · 051-507-3353, 3354<br>
이 페이지는 일반적인 법률 정보이며, 구체적인 사건은 기록을 검토한 뒤에 말씀드릴 수 있습니다. <a href="privacy.html">개인정보처리방침</a></div></footer>
<div class="mbar" aria-label="빠른 상담"><a class="call" href="tel:0515073353">전화 상담</a><a href="https://talk.naver.com/W5TLFR" target="_blank" rel="noopener">네이버 톡톡</a><a href="https://pf.kakao.com/_pQZxlG/chat" target="_blank" rel="noopener">카카오톡</a></div>
<script src="assets/area.js" defer></script>
</body>
</html>
"""


for p in PAGES:
    (ROOT / f"{p['slug']}.html").write_text(page(p), encoding="utf-8")
    print("만듦:", p["slug"] + ".html")
