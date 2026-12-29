"""가온메모리(가상)의 영업·마케팅 데이터를 만든다. 모든 거래, 단가, 수량은 가상이고 통화 cr도 가상 단위다.
기준일은 2026-12-28. 난수 씨앗을 고정해 누가 실행해도 같은 결과가 나온다."""
import csv, random
from datetime import date, timedelta
from pathlib import Path

OUT = Path(__file__).parent / "data/sim"
OUT.mkdir(parents=True, exist_ok=True)
rnd = random.Random(20261228)
TODAY = date(2026, 12, 28)
Q = ["1Q27", "2Q27", "3Q27", "4Q27"]

def save(name, header, rows):
    with open(OUT / f"{name}.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)

def rows(text):
    return [[c.strip() for c in l.split("|")] for l in text.strip().splitlines()]

save("quarters", "id label startDate endDate next", rows("""
Q_1Q27|1Q27|2027-01-01|2027-03-31|Q_2Q27
Q_2Q27|2Q27|2027-04-01|2027-06-30|Q_3Q27
Q_3Q27|3Q27|2027-07-01|2027-09-30|Q_4Q27
Q_4Q27|4Q27|2027-10-01|2027-12-31|"""))

save("own_sites", "id label siteRole city", rows("""
G_F1|가온 1공장|DRAM 1z와 1b 전공정|가온시
G_F2|가온 2공장|DRAM 1c 전공정|가온시
G_F3|가온 3공장|NAND 전공정|가온시
G_K1|가온 패키징센터|HBM 적층과 테스트|가온시
G_K2|가온 모듈센터|일반 패키징과 모듈과 SSD|가온시"""))

EMP = rows("""
E01|박 매니저|글로벌영업 1팀|대형 클라우드 담당
E02|이 매니저|글로벌영업 1팀|AI 칩 담당
E03|최 매니저|글로벌영업 2팀|서버와 스토리지 담당
E04|정 매니저|글로벌영업 2팀|PC와 유통 담당
E05|강 매니저|글로벌영업 3팀|모바일 담당
E06|조 매니저|글로벌영업 3팀|차량과 산업 담당
E07|윤 매니저|상품기획팀|HBM과 서버 DRAM 기획
E08|장 매니저|상품기획팀|NAND와 모바일 기획
E09|임 매니저|시장분석팀|시장조사와 가격 분석
E10|한 매니저|수급기획팀|수요와 공급 조정
E11|오 매니저|기술영업팀|고객 인증과 품질 대응
E12|서 매니저|계약관리팀|계약과 수출통제""")
save("employees", "id label team role", EMP)

# id, 이름, 제품군, 공정, 전공정, 후공정, 월 투입(천 장) 4분기, 총다이, 전공정수율, 개당 다이, 후공정수율, 제조 주수, 기준단가, 상태, 수요/공급 비율 4분기
SKU = [
 ("SK_H4_36","GM-HBM4-36 (12단)","HBM4","N_D1C","G_F2","G_K1",[34,38,42,46],420,.62,12,.80,26,1000,"양산",[1.26,1.22,1.16,1.10]),
 ("SK_H4_48","GM-HBM4-48 (16단)","HBM4","N_D1C","G_F2","G_K1",[2,4,8,12],420,.62,16,.62,30,1450,"고객 인증",[1.35,1.30,1.25,1.20]),
 ("SK_H3E_36","GM-HBM3E-36 (12단)","HBM3E","N_D1B","G_F1","G_K1",[26,24,20,16],500,.76,12,.88,24,620,"양산",[1.06,1.02,.96,.90]),
 ("SK_RD_64","GM-RDIMM-64GB","RDIMM","N_D1B","G_F1","G_K2",[48,48,50,50],1250,.89,40,.98,16,300,"양산",[1.12,1.08,1.02,.97]),
 ("SK_RD_128","GM-RDIMM-128GB","RDIMM","N_D1C","G_F2","G_K2",[24,26,28,30],700,.80,40,.97,18,680,"양산",[1.20,1.15,1.08,1.02]),
 ("SK_MR_128","GM-MRDIMM-128GB","MRDIMM","N_D1C","G_F2","G_K2",[5,6,7,8],700,.80,40,.95,20,760,"양산",[1.10,1.08,1.05,1.02]),
 ("SK_CXL_256","GM-CXL-256GB","CXLMEM","N_D1B","G_F1","G_K2",[2,2,3,3],1250,.89,144,.95,22,1500,"샘플",[.60,.70,.80,.90]),
 ("SK_SOC_192","GM-SOCAMM2-192GB","SOCAMM2","N_D1C","G_F2","G_K2",[14,16,18,20],900,.81,64,.94,20,900,"양산",[1.18,1.12,1.08,1.05]),
 ("SK_LP5_16","GM-LPDDR5X-16GB","LPDDR5X","N_D1B","G_F1","G_K2",[30,30,28,28],1300,.90,8,.98,14,70,"양산",[.97,.94,.92,.91]),
 ("SK_LP6_16","GM-LPDDR6-16GB","LPDDR6","N_D1C","G_F2","G_K2",[4,6,8,10],1200,.72,8,.97,16,92,"고객 인증",[.85,.95,1.05,1.08]),
 ("SK_AU_8","GM-Auto-LPDDR5X-8GB","LPDDR5X","N_D1B","G_F1","G_K2",[4,4,4,4],1300,.85,4,.97,20,48,"양산",[1.03,1.03,1.02,1.02]),
 ("SK_GD7_3","GM-GDDR7-24Gb","GDDR7","N_D1B","G_F1","G_K2",[10,10,10,10],850,.86,1,.98,14,12,"양산",[1.04,1.02,.99,.97]),
 ("SK_D4_16","GM-DDR4-16Gb","DDR4","N_D1Z","G_F1","G_K2",[7,6,5,4],1400,.94,1,.99,12,7,"단종 예고",[1.15,1.20,1.25,1.30]),
 ("SK_EST_7","GM-eSSD-TLC-7.68TB","ESSD_TLC","N_V8","G_F3","G_K2",[30,30,30,28],700,.88,70,.98,16,900,"양산",[1.06,.98,.92,.88]),
 ("SK_ESQ_122","GM-eSSD-QLC-122TB","ESSD_QLC","N_V9","G_F3","G_K2",[22,24,26,28],600,.80,520,.96,20,11000,"양산",[1.10,1.02,.95,.90]),
 ("SK_CS_1","GM-cSSD-1TB","CSSD","N_V8","G_F3","G_K2",[16,16,14,14],700,.88,9,.98,12,85,"양산",[.92,.86,.82,.80]),
 ("SK_UFS_512","GM-UFS4.1-512GB","UFS","N_V8","G_F3","G_K2",[10,10,10,10],700,.88,4,.98,12,48,"양산",[.95,.91,.88,.87]),
]
save("skus", "id label ofFamily madeOn madeAt packagedAt leadTimeWeeks listPrice skuStatus",
     [[s[0], s[1], *s[2:6], s[11], s[12], s[13]] for s in SKU])
PRICE = {s[0]: s[12] for s in SKU}
supply, demand, sp = {}, {}, []
for s in SKU:
    for i, q in enumerate(Q):
        wafers = s[6][i]
        # 공급량(천 개) = 월 투입 x 3개월 x 장당 총다이 x 전공정수율 / 개당 다이 수 x 후공정수율
        units = wafers * 3 * s[7] * s[8] / s[9] * s[10]
        supply[s[0], q], demand[s[0], q] = units, units * s[14][i]
        sp.append([f"SP_{s[0][3:]}_{q}", f"{s[1]} {q} 공급계획", s[0], "Q_" + q, wafers, round(units, 1)])
save("supply_plan", "id label forSku inQuarter waferKwpm supplyK", sp)

ACC = rows("""
A_CSP1|하이퍼스케일러 A|SEG_CSP|미국|전략|E01
A_CSP2|하이퍼스케일러 B|SEG_CSP|미국|전략|E01
A_CSP3|하이퍼스케일러 C|SEG_CSP|미국|전략|E01
A_CSP4|아시아 클라우드 D|SEG_CSP|한국|일반|E01
A_CSP5|중국 클라우드 E|SEG_CSP|중국|주요|E01
A_NEO1|AI 클라우드 F|SEG_NEO|미국|주요|E01
A_NEO2|AI 클라우드 G|SEG_NEO|네덜란드|일반|E01
A_AI1|가속기 업체 H|SEG_AICHIP|미국|전략|E02
A_AI2|가속기 업체 I|SEG_AICHIP|미국|전략|E02
A_AI3|맞춤형 칩 업체 J|SEG_AICHIP|미국|주요|E02
A_AI4|NPU 업체 K|SEG_AICHIP|한국|일반|E02
A_AI5|중국 AI 칩 업체 L|SEG_AICHIP|중국|일반|E02
A_SV1|서버 제조사 M|SEG_SERVER|미국|전략|E03
A_SV2|서버 제조사 N|SEG_SERVER|미국|주요|E03
A_SV3|서버 ODM O|SEG_SERVER|대만|주요|E03
A_ST1|스토리지 업체 P|SEG_STORAGE|미국|주요|E03
A_PC1|PC 제조사 Q|SEG_PC|미국|주요|E04
A_PC2|PC 제조사 R|SEG_PC|대만|일반|E04
A_MB1|스마트폰 업체 S|SEG_MOBILE|미국|전략|E05
A_MB2|스마트폰 업체 T|SEG_MOBILE|중국|주요|E05
A_MB3|스마트폰 업체 U|SEG_MOBILE|한국|주요|E05
A_CN1|게임기 업체 V|SEG_CONSUMER|일본|주요|E04
A_AU1|완성차 업체 W|SEG_AUTO|독일|주요|E06
A_AU2|차량 부품사 X|SEG_AUTO|한국|일반|E06
A_NW1|네트워크 장비사 Y|SEG_NETWORK|미국|일반|E06
A_CH1|모듈 업체 Z|SEG_CHANNEL|대만|일반|E04
A_IN1|산업용 PC 업체 AA|SEG_INDUSTRIAL|대만|일반|E06""")
save("accounts", "id label inSegment country tier managedBy", ACC)
NAME = {a[0]: a[1] for a in ACC}
MGR = {a[0]: a[5] for a in ACC}

# 품목별 고객 비중(합계 1). HBM은 칩 업체와 일부 자체 칩을 만드는 클라우드가 산다
SHARE = {
 "SK_H4_36": dict(A_AI1=.55, A_AI2=.25, A_AI3=.14, A_CSP3=.06),
 "SK_H4_48": dict(A_AI1=.70, A_AI2=.30),
 "SK_H3E_36": dict(A_AI1=.25, A_AI2=.10, A_AI3=.35, A_CSP1=.12, A_CSP2=.13, A_AI4=.05),
 "SK_RD_64": dict(A_CSP1=.18, A_CSP2=.18, A_CSP3=.12, A_CSP4=.05, A_CSP5=.12, A_SV1=.14, A_SV2=.08, A_SV3=.08, A_NEO1=.03, A_ST1=.02),
 "SK_RD_128": dict(A_CSP1=.26, A_CSP2=.24, A_CSP3=.18, A_SV1=.14, A_SV3=.10, A_NEO1=.05, A_NEO2=.03),
 "SK_MR_128": dict(A_CSP1=.40, A_CSP2=.35, A_SV1=.25),
 "SK_CXL_256": dict(A_CSP2=.60, A_SV1=.40),
 "SK_SOC_192": dict(A_AI1=.70, A_CSP1=.15, A_SV3=.15),
 "SK_LP5_16": dict(A_MB1=.35, A_MB2=.28, A_MB3=.22, A_PC1=.09, A_PC2=.06),
 "SK_LP6_16": dict(A_MB2=.45, A_MB3=.35, A_MB1=.20),
 "SK_AU_8": dict(A_AU1=.60, A_AU2=.40),
 "SK_GD7_3": dict(A_AI1=.60, A_AI2=.20, A_CN1=.20),
 "SK_D4_16": dict(A_NW1=.35, A_IN1=.30, A_CH1=.20, A_AU2=.15),
 "SK_EST_7": dict(A_CSP1=.25, A_CSP2=.22, A_CSP3=.15, A_CSP5=.08, A_SV1=.12, A_ST1=.13, A_NEO1=.05),
 "SK_ESQ_122": dict(A_CSP1=.30, A_CSP3=.28, A_ST1=.22, A_NEO1=.12, A_NEO2=.08),
 "SK_CS_1": dict(A_PC1=.42, A_PC2=.30, A_CH1=.28),
 "SK_UFS_512": dict(A_MB2=.40, A_MB3=.38, A_AU1=.22),
}
for k, v in SHARE.items():
    assert abs(sum(v.values()) - 1) < 1e-9, k
# 고객이 실제보다 부풀려 요청하는 정도. 품귀 때 여러 곳에 겹쳐 주문하는 습관을 반영한다
INFLATE = dict(SEG_CSP=1.10, SEG_NEO=1.35, SEG_AICHIP=1.08, SEG_SERVER=1.18, SEG_CHANNEL=1.30)
SEG = {a[0]: a[2] for a in ACC}
fc = []
for sku, sh in SHARE.items():
    for acc, r in sh.items():
        for q in Q:
            judged = demand[sku, q] * r
            asked = judged * INFLATE.get(SEG[acc], 1.05) * rnd.uniform(.97, 1.03)
            fc.append([f"FC_{acc[2:]}_{sku[3:]}_{q}", f"{NAME[acc]} {sku[3:]} {q} 수요", acc, sku, "Q_" + q, round(asked, 1), round(judged, 1)])
save("forecasts", "id label fromAccount forSku inQuarter requestedK judgedK", fc)

LTA_SEG = {"SEG_CSP", "SEG_AICHIP", "SEG_AUTO"}
SHORT_END = {("A_CSP1", "SK_RD_64"): date(2027, 3, 31), ("A_AI3", "SK_H3E_36"): date(2027, 3, 31),
             ("A_CSP2", "SK_EST_7"): date(2027, 6, 30), ("A_AU1", "SK_AU_8"): date(2027, 6, 30)}
ct, by_type = [], {}
for sku, sh in SHARE.items():
    status = next(s[13] for s in SKU if s[0] == sku)
    if status in ("샘플", "고객 인증"):
        continue                                    # 인증 전 품목은 계약 대신 영업 기회로 관리한다
    for acc, r in sh.items():
        p, seg = PRICE[sku], SEG[acc]
        base = min(supply[sku, q] for q in Q) * r
        if seg in LTA_SEG:
            typ, cover, start = "LongTermAgreement", .70, date(2026, 7, 1)
            end = SHORT_END.get((acc, sku), date(2028, 12, 31))
            pre = 20 if seg != "SEG_AUTO" else 0
            row = ["상하한", round(p * .85, 1), round(p * 1.20, 1), "true", pre, end - timedelta(days=90)]
        elif seg in ("SEG_CHANNEL",):
            typ, cover, start, end = "SpotDeal", .30, date(2026, 12, 1), date(2027, 1, 31)
            row = ["현물 연동", "", "", "false", 0, ""]
        else:
            typ, cover, start, end = "QuarterlyContract", .60, date(2027, 1, 1), date(2027, 3, 31)
            row = ["분기 고정", round(p * .97, 1), round(p * 1.03, 1), "false", 0, end - timedelta(days=30)]
        country = next(a[3] for a in ACC if a[0] == acc)
        review = "해당 없음" if country != "중국" else "완료"
        by_type.setdefault(typ, []).append(
            [f"CT_{acc[2:]}_{sku[3:]}", f"{NAME[acc]} {sku[3:]} 계약", acc, sku, start, end,
             round(base * cover, 1), *row, "유효", review])
H = "id label buyer forSku startDate endDate quarterlyMinK priceType floorPrice ceilingPrice takeOrPay prepaymentPct noticeDate contractStatus exportReview"
for typ, f in [("LongTermAgreement", "contracts_lta"), ("QuarterlyContract", "contracts_quarterly"), ("SpotDeal", "contracts_spot")]:
    save(f, H, by_type[typ])

inv = []
WEEKS = {"SK_H4_36": .3, "SK_H3E_36": .8, "SK_RD_64": .9, "SK_RD_128": .5, "SK_MR_128": .6, "SK_SOC_192": .5, "SK_LP5_16": 3.5,
         "SK_AU_8": 2.0, "SK_GD7_3": 1.2, "SK_D4_16": 1.0, "SK_EST_7": 1.6, "SK_ESQ_122": 1.4, "SK_CS_1": 7.5, "SK_UFS_512": 5.0}
AGE = {"SK_CS_1": 74, "SK_UFS_512": 58, "SK_LP5_16": 41}
for sku, w in WEEKS.items():
    weekly = supply[sku, "1Q27"] / 13
    pack = next(s[5] for s in SKU if s[0] == sku)
    inv.append([f"INV_{sku[3:]}_FG", f"{sku[3:]} 완제품 재고", sku, pack, "완제품", round(weekly * w, 1), AGE.get(sku, 12)])
    inv.append([f"INV_{sku[3:]}_WIP", f"{sku[3:]} 재공", sku, pack, "재공", round(weekly * w * 1.5 + weekly * 2, 1), 9])
save("inventory", "id label forSku stockAt stockStage quantityK ageDays", inv)

save("material_stock", "id label ofMaterial stockAt onHandDays safetyDays nextArrival supplierCode", rows("""
MS_EUVPR|EUV 감광액 재고|M_EUVPR|G_F2|24|45|2027-02-10|감광액 공급처 1
MS_ARFPR|ArF 감광액 재고|M_ARFPR|G_F1|52|45|2027-01-15|감광액 공급처 2
MS_WAFER|실리콘 웨이퍼 재고|M_WAFER|G_F1|63|45|2027-01-08|웨이퍼 공급처 1
MS_ETCH|식각 가스 재고|M_ETCHGAS|G_F3|40|30|2027-01-12|가스 공급처 1
MS_WF6|WF6 재고|M_WF6|G_F3|26|30|2027-01-20|가스 공급처 2
MS_PREC|전구체 재고|M_PRECURSOR|G_F2|48|40|2027-01-18|전구체 공급처 1
MS_MUF|몰디드 언더필 재고|M_MUF|G_K1|33|30|2027-01-11|언더필 공급처 1
MS_PROBE|프로브 카드 재고|M_PROBE|G_K1|38|60|2027-02-25|프로브 공급처 1
MS_SUBST|패키지 기판 재고|M_SUBST|G_K2|45|30|2027-01-09|기판 공급처 1
MS_RCD|모듈용 버퍼와 전원 칩 재고|M_RCD|G_K2|35|30|2027-01-14|버퍼 공급처 1
MS_CTRL|SSD 컨트롤러 재고|M_CTRL|G_K2|58|40|2027-01-22|컨트롤러 공급처 1"""))

save("approval_rules", "id label maxDiscountPct approver", rows("""
AR_1|할인 3% 이하|3|담당 팀장
AR_2|할인 7% 이하|7|영업 임원
AR_3|할인 12% 이하|12|사업부 가격위원회"""))

save("quotes", "id label fromAccount forSku quotedPrice quantityK quoteDate quoteStatus managedBy", rows(f"""
QT_01|하이퍼스케일러 A RDIMM 64GB 갱신 견적|A_CSP1|SK_RD_64|306|520|2026-12-21|협의 중|E01
QT_02|PC 제조사 Q cSSD 물량 할인 견적|A_PC1|SK_CS_1|77.4|900|2026-12-22|승인 대기|E04
QT_03|스마트폰 업체 T UFS 견적|A_MB2|SK_UFS_512|46.1|1600|2026-12-18|협의 중|E05
QT_04|스토리지 업체 P QLC 견적|A_ST1|SK_ESQ_122|10450|4|2026-12-23|승인 대기|E03
QT_05|모듈 업체 Z cSSD 재고 처분 견적|A_CH1|SK_CS_1|72.3|1500|2026-12-24|승인 대기|E04
QT_06|서버 ODM O RDIMM 128GB 견적|A_SV3|SK_RD_128|700|45|2026-12-15|수락|E03"""))

save("opportunities", "id label fromAccount forSku opportunityStage targetQuarter expectedK winProbability competitor managedBy nextAction dueDate", rows("""
OP_01|가속기 업체 H 차세대 HBM4 16단|A_AI1|SK_H4_48|고객 인증|Q_3Q27|180|55|SK_hynix;Samsung_Electronics|E02|신뢰성 시험 중간 결과 공유|2027-01-22
OP_02|가속기 업체 I HBM4 증량|A_AI2|SK_H4_36|조건 협상|Q_2Q27|60|65|Samsung_Electronics;Micron|E02|2분기 증량 가능 물량 회신|2027-01-15
OP_03|하이퍼스케일러 B CXL 시범 도입|A_CSP2|SK_CXL_256|샘플 평가|Q_4Q27|20|35|SK_hynix|E01|평가 서버 구성 확정|2027-02-05
OP_04|스마트폰 업체 T LPDDR6 신모델|A_MB2|SK_LP6_16|고객 인증|Q_2Q27|1400|45|SK_hynix;CXMT|E05|발열 측정 자료 제출|2027-01-19
OP_05|스마트폰 업체 U LPDDR6 신모델|A_MB3|SK_LP6_16|설계 반영|Q_3Q27|1700|60|Samsung_Electronics|E05|수량 확정 회의|2027-02-12
OP_06|완성차 업체 W 차세대 통합 제어기|A_AU1|SK_AU_8|설계 반영|Q_4Q27|700|50|Micron|E06|10년 공급 보증서 초안 검토|2027-02-26
OP_07|스토리지 업체 P QLC 대용량 확대|A_ST1|SK_ESQ_122|조건 협상|Q_2Q27|6|50|Solidigm;Kioxia|E03|할인 승인 결과 회신|2027-01-08
OP_08|NPU 업체 K HBM3E 첫 양산|A_AI4|SK_H3E_36|조건 협상|Q_1Q27|25|70|SK_hynix|E02|물량 배정 확정|2027-01-12
OP_09|하이퍼스케일러 A RDIMM 장기계약 갱신|A_CSP1|SK_RD_64|조건 협상|Q_2Q27|600|75|Micron|E01|상하한 가격안 제시|2027-01-13
OP_10|맞춤형 칩 업체 J HBM4 전환|A_AI3|SK_H4_36|제안|Q_3Q27|120|40|SK_hynix|E02|HBM3E 계약 만료 전 전환 계획 제안|2027-01-29"""))

save("trips", "id label visits traveler startDate endDate city purpose tripStatus relatedTo duringEvent", rows("""
TR_01|하이퍼스케일러 A 갱신 협상 출장|A_CSP1|E01;E12|2027-01-11|2027-01-14|시애틀|RDIMM 장기계약 가격 상하한 협의|확정|OP_09|
TR_02|가속기 업체 H 기술 회의 출장|A_AI1|E02;E11|2027-01-20|2027-01-23|산호세|HBM4 16단 인증 중간 점검|확정|OP_01|
TR_03|GTC 고객 연쇄 면담|A_AI1;A_AI2;A_AI3|E02;E07|2027-03-14|2027-03-19|산호세|차세대 로드맵 면담과 경쟁사 발표 청취|계획|OP_02;OP_10|EV_GTC
TR_04|MWC 모바일 고객 면담|A_MB2;A_MB3|E05;E08|2027-02-28|2027-03-04|바르셀로나|LPDDR6 신모델 일정 확인|계획|OP_04;OP_05|EV_MWC
TR_05|스토리지 업체 P 조건 협상|A_ST1|E03|2027-01-06|2027-01-08|산타클라라|QLC 물량과 할인 협의|확정|OP_07|
TR_06|완성차 업체 W 품질 회의|A_AU1|E06;E11|2027-02-08|2027-02-11|뮌헨|저온 부팅 이슈 원인 설명|계획|OP_06|
TR_07|COMPUTEX 유통과 서버 고객 면담|A_SV3;A_PC2;A_CH1|E03;E04|2027-05-31|2027-06-04|타이베이|하반기 수요와 재고 점검|계획||EV_CPX"""))

save("claims", "id label fromAccount forSku severity claimStatus raisedOn dueDate ownerTeam nextAction", rows("""
CL_01|HBM4 일부 로트 고온 속도 편차|A_AI1|SK_H4_36|높음|분석 중|2026-12-09|2027-01-08|기술영업팀|로트 추적과 재시험 결과 제출
CL_02|RDIMM 64GB 납기 지연 2주|A_CSP1|SK_RD_64|중간|조치 중|2026-12-14|2027-01-05|수급기획팀|분할 출하 일정 제시
CL_03|차량용 LPDDR5X 저온 부팅 실패 재현|A_AU1|SK_AU_8|높음|분석 중|2026-12-03|2027-01-29|기술영업팀|원인 분석 보고서 작성
CL_04|QLC SSD 펌웨어 로그 누락|A_ST1|SK_ESQ_122|낮음|조치 중|2026-12-17|2027-01-10|기술영업팀|펌웨어 수정본 전달
CL_05|DDR4 단종 일정 문의|A_NW1|SK_D4_16|중간|답변 대기|2026-12-20|2027-01-15|상품기획팀|마지막 구매 일정 안내
CL_06|UFS 포장 라벨 오류|A_MB3|SK_UFS_512|낮음|종결|2026-11-20|2026-12-04|기술영업팀|"""))

save("work_processes", "id label ownerTeam cadence readsClass writesClass kpi hasNextProcess", rows("""
WP01|시장조사와 경쟁 분석|시장분석팀|주간|MarketFact;Source;VendorProduct|MarketFact|전망 오차율|WP02
WP02|수요예측 취합과 보정|수급기획팀|월간|Forecast;MarketFact;Account|Forecast|예측 정확도|WP05
WP03|자재 투입과 확보|구매팀|주간|MaterialStock;Material;SupplyPlan|MaterialStock|안전재고 미달 건수|WP04
WP04|생산계획과 웨이퍼 투입|생산기획팀|월간|SKU;TechNode;MaterialStock;Forecast|SupplyPlan|계획 달성률|WP05
WP05|공급 배분(S&OP)|수급기획팀|월간|Forecast;SupplyPlan;Contract;Inventory|SupplyPlan|납기 준수율|WP06
WP06|가격 전략과 견적|글로벌영업|분기|MarketFact;Contract;Quote;ApprovalRule|Quote|평균 단가 달성률|WP07
WP07|계약 협상과 체결|계약관리팀|수시|Quote;Contract;Regulation|Contract|갱신율|WP08
WP08|주문과 납기 관리|글로벌영업|일간|Contract;Inventory;SupplyPlan|Contract|납기 준수율|WP09
WP09|재고 관리|수급기획팀|주간|Inventory;Forecast|Inventory|재고일수|WP05
WP10|고객 인증과 설계 반영|기술영업팀|수시|Opportunity;SKU;Platform|Opportunity|인증 통과 기간|WP07
WP11|고객 이슈 대응|기술영업팀|수시|Claim;SKU;Account|Claim|평균 해결일|WP08
WP12|출장과 고객 면담|글로벌영업|수시|Trip;Opportunity;Claim;Contract|Trip;Opportunity|후속 조치 완료율|WP06
WP13|상품기획과 로드맵|상품기획팀|분기|MarketFact;Platform;VendorProduct;SKU|SKU|신제품 매출 비중|WP04
WP14|전시회와 마케팅 콘텐츠|마케팅팀|분기|Event;SKU;VendorProduct|Event|유효 상담 건수|WP12
WP15|수출통제와 규정 준수|계약관리팀|수시|Regulation;Account;Contract|Contract|미심사 출하 건수|WP08
WP16|실적 분석과 경영 보고|영업기획팀|월간|Contract;Forecast;Inventory;MarketFact|MarketFact|보고 작성 시간|WP01"""))

save("ax_cases", "id label supportsProcess axPattern needsClass valueScore readinessScore riskLevel humanGate", rows("""
AX01|시장 뉴스 일일 요약과 출처 등급 표시|WP01|검색과 요약|MarketFact;Source|3|5|낮음|발송 전 담당자 확인
AX02|수요예측 이상치 탐지와 질문 작성|WP02|통계와 생성|Forecast;MarketFact|4|4|중간|보정값은 담당자가 확정
AX03|소재 차질의 고객 영향 분석|WP03|그래프 질의|MaterialStock;Material;SKU;Contract|5|4|중간|고객 통보는 팀장 승인
AX04|공급 배분 초안 작성|WP05|규칙과 최적화|Forecast;SupplyPlan;Contract|5|3|높음|배분은 S&OP 회의에서 확정
AX05|견적 할인 승인 경로 자동 안내|WP06|규칙 검증|Quote;ApprovalRule|3|5|낮음|승인은 권한자가 수행
AX06|계약 만료와 통보 기한 알림|WP07|규칙 검증|Contract|4|5|낮음|갱신 여부는 담당자 결정
AX07|계약서 조항 추출과 위험 표시|WP07|문서 추출|Contract|4|2|높음|법무 검토 필수
AX08|출장 전 고객 브리프 자동 작성|WP12|그래프 질의와 생성|Trip;Opportunity;Claim;Contract|4|4|중간|출장자가 사실 확인
AX09|면담 기록에서 후속 조치 추출|WP12|문서 추출|Trip;Opportunity|3|3|중간|담당자가 등록 확정
AX10|고객 이슈 유사 사례 검색|WP11|검색|Claim;SKU|4|3|중간|원인 판단은 기술팀
AX11|장기 재고 처분 후보 추천|WP09|규칙과 통계|Inventory;Forecast;Account|4|4|중간|가격은 승인 규칙 적용
AX12|경쟁 제품 비교표 갱신|WP13|검색과 추출|VendorProduct;Source|3|4|낮음|게시 전 기획 확인
AX13|수출통제 사전 점검|WP15|규칙 검증|Regulation;Account;Contract|5|4|높음|최종 판정은 전문 담당자
AX14|월간 실적 보고 초안|WP16|질의와 생성|Contract;Forecast;Inventory|3|4|낮음|수치는 질의 결과만 사용
AX15|전시회 상담 준비 자료 생성|WP14|생성|Event;Account;SKU|2|4|낮음|대외 공개 전 검토"""))
print("가상 데이터 생성 완료:", len(fc), "개 수요예측,", sum(map(len, by_type.values())), "개 계약")
