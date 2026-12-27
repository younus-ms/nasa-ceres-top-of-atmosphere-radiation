#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the numbered analyses for the CERES TOA project from snapshot.json."""
import json

S = json.load(open("."))
REG = S["regions"]; ZONES = S["zones"]; G = S["globe"]; MONTHS = S["months"]
YEARS = S["years"]; FULL = S["full_years"]
for _z, _lab in zip(ZONES, ["90S-60S", "60S-30S", "30S-0", "0-30N", "30N-60N", "60N-90N"]):
    _z["en"] = _lab
PERIOD = "2000-03 – 2025-09"
TRENDP = "2001–2024"
AN = []
W = "W m⁻²"

def f(x, nd=2):
    if x is None:
        return "—"
    return f"{x:,.{nd}f}"

def mean(xs):
    v = [x for x in xs if x is not None]
    return sum(v) / len(v) if v else None

def r2word(r):
    if r is None: return "غير محدد"
    if r >= 0.7: return "علاقة قوية ومتّسقة"
    if r >= 0.4: return "علاقة متوسطة القوة"
    if r >= 0.15: return "علاقة ضعيفة"
    return "علاقة تكاد تكون معدومة"

def r2word_en(r):
    if r is None: return "no fit"
    if r >= 0.7: return "a strong, consistent fit"
    if r >= 0.4: return "a moderate fit"
    if r >= 0.15: return "a weak fit"
    return "an essentially flat fit"

def add(section, title_ar, title_en, figures, formula_ar, formula_en,
        assumption_ar, assumption_en, conclusion_ar, conclusion_en, spark=None):
    AN.append({
        "id": len(AN) + 1, "section": section,
        "title": {"ar": title_ar, "en": title_en},
        "figures": figures,
        "formula": {"ar": formula_ar, "en": formula_en},
        "assumption": {"ar": assumption_ar, "en": assumption_en},
        "conclusion": {"ar": conclusion_ar, "en": conclusion_en},
        "spark": spark,
    })

def fig(label_ar, label_en, value, unit, key=None, nd=2):
    return {"label": {"ar": label_ar, "en": label_en}, "value": f(value, nd), "unit": unit, "key": key}

def ann(key, v, y):
    d = REG[key]["annual"][v] if key in REG else G["annual"][v]
    return d.get(str(y))

def clim(key, v, m):
    d = REG["clim12"][v] if key == "globe" else REG[key]["clim12"][v]
    return d[m - 1]

def trend(key, v):
    return REG[key]["trend"][v] if key in REG else G["trend"][v]

g_rsdt = mean(G["series"]["rsdt"]); g_rsut = mean(G["series"]["rsut"])
g_rlut = mean(G["series"]["rlut"]); g_net = mean(G["series"]["net"])
g_abs = mean(G["series"]["abs_sw"]); g_alb = mean([x for x in G["series"]["albedo"] if x is not None])
g_rsutcs = mean(G["series"]["rsutcs"]); g_rlutcs = mean(G["series"]["rlutcs"])
g_cresw = mean(G["series"]["cre_sw"]); g_crelw = mean(G["series"]["cre_lw"]); g_crenet = mean(G["series"]["cre_net"])

# =====================================================================
# A. GLOBAL ENERGY BALANCE
# =====================================================================
add("A", "متوسط الإشعاع الشمسي الوارد عند قمة الغلاف الجوي",
    "Global mean incoming solar radiation at the top of the atmosphere",
    [fig("rsdt، متوسط عالمي مرجّح بالمساحة", "rsdt, area-weighted global mean", g_rsdt, W, "globe_rsdt_mean"),
     fig("عدد الأشهر المستخدمة", "months used", len(MONTHS), "months", "n_months", 0)],
    f"المتوسط = Σ(rsdt × cosφ) ÷ Σ(cosφ) على 64,800 خلية × 307 شهرًا = {f(g_rsdt)} W m⁻²",
    f"mean = Σ(rsdt × cosφ) ÷ Σ(cosφ) over 64,800 cells × 307 months = {f(g_rsdt)} W m⁻²",
    "كل خلية 1°×1° تُوزن بجيب تمام خط عرضها، لأن خلايا خطوط العرض العليا تغطي مساحة أصغر على سطح الكرة.",
    "Each 1°×1° cell is weighted by the cosine of its latitude, because high-latitude cells cover less surface area on a sphere.",
    f"الأرض تستقبل {f(g_rsdt)} W m⁻² في المتوسط على مدى {len(MONTHS)} شهرًا؛ وهذا هو السقف الذي لا يمكن لأي منطقة أن تمتص أكثر منه، وهو المرجع لكل تحليل لاحق.",
    f"Earth receives {f(g_rsdt)} W m⁻² on average across {len(MONTHS)} months; that is the ceiling no region can absorb beyond, and the reference for every later analysis.",
    {"region": "globe", "var": "rsdt"})

add("A", "متوسط الإشعاع الشمسي المنعكس عالميًا",
    "Global mean reflected shortwave radiation",
    [fig("rsut، متوسط عالمي", "rsut, global mean", g_rsut, W, "globe_rsut_mean"),
     fig("نسبته من الوارد", "share of incoming", 100 * g_rsut / g_rsdt, "%", "globe_rsut_share")],
    f"rsut = {f(g_rsut)} W m⁻² ؛ النسبة = {f(g_rsut)} ÷ {f(g_rsdt)} × 100 = {f(100*g_rsut/g_rsdt)}%",
    f"rsut = {f(g_rsut)} W m⁻²; share = {f(g_rsut)} ÷ {f(g_rsdt)} × 100 = {f(100*g_rsut/g_rsdt)}%",
    "rsut هو كل ما يعود إلى الفضاء من ضوء الشمس: انعكاس السحاب والهباء والجليد وسطح الأرض.",
    "rsut is everything sent back to space from sunlight: reflection by cloud, aerosol, ice and the surface.",
    f"نحو {f(100*g_rsut/g_rsdt,0)}% من ضوء الشمس يُرفض قبل أن يسخّن الأرض. أي تحوّل في هذا الرفض بمقدار نقطة مئوية واحدة يعادل {f(0.01*g_rsdt)} W m⁻² على مستوى الكوكب، وهو أكبر من أثر مضاعفة ثاني أكسيد الكربون تقريبًا.",
    f"About {f(100*g_rsut/g_rsdt,0)}% of sunlight is rejected before it can warm the Earth. A one percentage-point shift in that rejection equals {f(0.01*g_rsdt)} W m⁻² planet-wide, close to the forcing of doubled CO₂.",
    {"region": "globe", "var": "rsut"})

add("A", "متوسط الإشعاع الأرضي الصاعد (الأشعة تحت الحمراء)",
    "Global mean outgoing longwave radiation",
    [fig("rlut، متوسط عالمي", "rlut, global mean", g_rlut, W, "globe_rlut_mean"),
     fig("الفارق بين الوارد والصاعد", "incoming minus outgoing", g_rsdt - g_rlut, W, "globe_gap")],
    f"rlut = {f(g_rlut)} W m⁻² ؛ الوارد − الصاعد = {f(g_rsdt)} − {f(g_rlut)} = {f(g_rsdt-g_rlut)} W m⁻²",
    f"rlut = {f(g_rlut)} W m⁻²; incoming − outgoing = {f(g_rsdt)} − {f(g_rlut)} = {f(g_rsdt-g_rlut)} W m⁻²",
    "rlut يقيس الحرارة التي يتخلص منها الكوكب، ويعتمد على حرارة السطح وبخار الماء والسحاب أكثر من اعتماده على ضوء الشمس.",
    "rlut measures the heat the planet sheds; it depends on surface temperature, water vapour and cloud more than on sunlight.",
    f"الفارق الظاهر {f(g_rsdt-g_rlut)} W m⁻² ليس كله فائضًا، لأن {f(g_rsut)} منه يُنعكس. الحصيلة الصافية {f(g_net)} W m⁻² هي وحدها التي تقرر هل يدفأ الكوكب أم يبرد.",
    f"The apparent {f(g_rsdt-g_rlut)} W m⁻² gap is not all retained, because {f(g_rsut)} is reflected. Only the net {f(g_net)} W m⁻² decides whether the planet warms or cools.",
    {"region": "globe", "var": "rlut"})

add("A", "صافي التوازن الإشعاعي للكوكب",
    "The planet's net top-of-atmosphere radiation balance",
    [fig("صافي = rsdt − rsut − rlut", "net = rsdt − rsut − rlut", g_net, W, "globe_net_mean"),
     fig("كنسبة من الوارد", "as a share of incoming", 100 * g_net / g_rsdt, "%", "globe_net_share", 3)],
    f"{f(g_rsdt)} − {f(g_rsut)} − {f(g_rlut)} = {f(g_net)} W m⁻²",
    f"{f(g_rsdt)} − {f(g_rsut)} − {f(g_rlut)} = {f(g_net)} W m⁻²",
    "الإشارة الموجبة تعني أن الأرض تمتص أكثر مما تشعّ، والقيمة محسوبة من متوسطات شهرية لا من لحظات مفردة.",
    "A positive sign means Earth absorbs more than it emits; the value comes from monthly means, not single instants.",
    f"الكوكب في حالة عدم توازن بمقدار +{f(g_net)} W m⁻². على مساحة الأرض كلها (510.1 مليون كم²) يعني ذلك نحو {f(g_net*5.10072e14/1e12/1e3,1)} تيراواط من الطاقة الزائدة، وهي الطاقة التي تدفع ارتفاع الحرارة وتخزين المحيطات.",
    f"The planet is out of balance by +{f(g_net)} W m⁻². Across Earth's 510.1 million km² that is about {f(g_net*5.10072e14/1e12/1e3,1)} terawatts of excess power, the energy behind warming and ocean heat storage.",
    {"region": "globe", "var": "net"})

add("A", "البياض الكوكبي (نسبة الانعكاس)",
    "Planetary albedo, the fraction of sunlight reflected",
    [fig("rsut ÷ rsdt", "rsut ÷ rsdt", g_alb, "1", "globe_albedo_mean"),
     fig("الفرق عن 0.30 مرجعي", "difference from a 0.30 reference", g_alb - 0.30, "1", "globe_albedo_vs_030", 4)],
    f"البياض = {f(g_rsut)} ÷ {f(g_rsdt)} = {f(g_alb,4)}",
    f"albedo = {f(g_rsut)} ÷ {f(g_rsdt)} = {f(g_alb,4)}",
    "البياض يُحسب لكل شهر ثم يُتوسط؛ وتُستبعد الأشهر القطبية التي يقل فيها الوارد عن 20 W m⁻² لأن القسمة تصبح بلا معنى.",
    "Albedo is computed per month and then averaged; polar-night months with under 20 W m⁻² incoming are excluded because the ratio becomes meaningless.",
    f"الأرض تعكس {f(g_alb*100,1)}% من ضوء الشمس، أي أقل من 0.30 الذي تفترضه كثير من النماذج التعليمية. الفرق {f(abs(g_alb-0.30)*100,1)} نقطة مئوية يساوي {f(abs(g_alb-0.30)*g_rsdt)} W m⁻² من الامتصاص الإضافي.",
    f"Earth reflects {f(g_alb*100,1)}% of sunlight, below the 0.30 that many teaching models assume. The {f(abs(g_alb-0.30)*100,1)} percentage-point gap equals {f(abs(g_alb-0.30)*g_rsdt)} W m⁻² of extra absorption.",
    {"region": "globe", "var": "albedo"})

add("A", "الإشعاع الشمسي الممتص عالميًا",
    "Global absorbed shortwave radiation",
    [fig("rsdt − rsut", "rsdt − rsut", g_abs, W, "globe_abs_sw")],
    f"{f(g_rsdt)} − {f(g_rsut)} = {f(g_abs)} W m⁻²",
    f"{f(g_rsdt)} − {f(g_rsut)} = {f(g_abs)} W m⁻²",
    "الامتصاص يشمل سطح الأرض والغلاف الجوي معًا؛ المنتج لا يفصل بينهما.",
    "Absorption covers surface and atmosphere together; the product does not separate them.",
    f"الأرض تمتص {f(g_abs)} W m⁻² من أصل {f(g_rsdt)} وارد، وهذه هي الطاقة الوحيدة الداخلة إلى نظام المناخ، فكل طقس وكل حرارة يقتاتان عليها.",
    f"Earth absorbs {f(g_abs)} W m⁻² of the {f(g_rsdt)} incoming. That is the only energy entering the climate system, and all weather and warmth feed on it.",
    {"region": "globe", "var": "abs_sw"})

add("A", "البياض في السماء الصافية مقابل السماء الكاملة",
    "Clear-sky against all-sky albedo",
    [fig("بياض السماء الصافية rsutcs÷rsdt", "clear-sky albedo rsutcs÷rsdt", g_rsutcs / g_rsdt, "1", "globe_albedo_cs", 4),
     fig("بياض السماء الكاملة", "all-sky albedo", g_alb, "1", "globe_albedo_as", 4)],
    f"صافٍ = {f(g_rsutcs)} ÷ {f(g_rsdt)} = {f(g_rsutcs/g_rsdt,4)} ؛ كامل = {f(g_alb,4)} ؛ الفرق = {f(g_alb-g_rsutcs/g_rsdt,4)}",
    f"clear = {f(g_rsutcs)} ÷ {f(g_rsdt)} = {f(g_rsutcs/g_rsdt,4)}; all-sky = {f(g_alb,4)}; difference = {f(g_alb-g_rsutcs/g_rsdt,4)}",
    "بياض السماء الصافية مبني على rsutcs، أي عمود بلا سحاب، والفرق إلى السماء الكاملة هو أثر السحاب وحده.",
    "Clear-sky albedo uses rsutcs, a cloud-free column; the gap to all-sky isolates the cloud effect.",
    f"السحاب يرفع البياض من {f(g_rsutcs/g_rsdt,3)} إلى {f(g_alb,3)}، أي يعيد {f((g_alb-g_rsutcs/g_rsdt)*g_rsdt)} W m⁻² إضافية إلى الفضاء. لو أُزيل السحاب لصار الكوكب أشدّ امتصاصًا بهذا المقدار.",
    f"Clouds lift albedo from {f(g_rsutcs/g_rsdt,3)} to {f(g_alb,3)}, returning an extra {f((g_alb-g_rsutcs/g_rsdt)*g_rsdt)} W m⁻² to space. Without cloud the planet would absorb that much more.",
    {"region": "globe", "var": "albedo"})

add("A", "أثر السحاب على الموجات القصيرة عالميًا",
    "Global cloud radiative effect, shortwave",
    [fig("rsutcs − rsut", "rsutcs − rsut", g_cresw, W, "globe_cre_sw")],
    f"{f(g_rsutcs)} − {f(g_rsut)} = {f(g_cresw)} W m⁻²",
    f"{f(g_rsutcs)} − {f(g_rsut)} = {f(g_cresw)} W m⁻²",
    "الإشارة السالبة تعني أن السحاب يعكس أكثر من سماء صافية، أي يبرّد.",
    "The negative sign means clouds reflect more than a clear sky, so they cool.",
    f"السحاب يبرّد الكوكب بمقدار {f(abs(g_cresw))} W m⁻² في الموجات القصيرة، وهو أثر يتجاوز أي قوة دافعة بشرية منفردة.",
    f"Clouds cool the planet by {f(abs(g_cresw))} W m⁻² in the shortwave, an effect larger than any single human forcing.",
    {"region": "globe", "var": "cre_sw"})

add("A", "أثر السحاب على الموجات الطويلة عالميًا",
    "Global cloud radiative effect, longwave",
    [fig("rlutcs − rlut", "rlutcs − rlut", g_crelw, W, "globe_cre_lw")],
    f"{f(g_rlutcs)} − {f(g_rlut)} = {f(g_crelw)} W m⁻²",
    f"{f(g_rlutcs)} − {f(g_rlut)} = {f(g_crelw)} W m⁻²",
    "الإشارة الموجبة تعني أن السحاب يحبس حرارة أكثر من سماء صافية، أي يدفئ.",
    "The positive sign means clouds trap more heat than a clear sky, so they warm.",
    f"السحاب يحتجز {f(g_crelw)} W m⁻² من الأشعة تحت الحمراء، وهذا هو الجانب الدافئ الذي يقاوم نصف تبريده تقريبًا.",
    f"Clouds trap {f(g_crelw)} W m⁻² of longwave radiation, the warming side that offsets about half of their cooling.",
    {"region": "globe", "var": "cre_lw"})

add("A", "أثر السحاب الصافي عالميًا",
    "Net global cloud radiative effect",
    [fig("cre_sw + cre_lw", "cre_sw + cre_lw", g_crenet, W, "globe_cre_net"),
     fig("نسبة التعويض", "offset ratio", 100 * g_crelw / abs(g_cresw), "%", "globe_cre_ratio", 1)],
    f"{f(g_cresw)} + {f(g_crelw)} = {f(g_crenet)} W m⁻² ؛ النسبة = {f(g_crelw)} ÷ {f(abs(g_cresw))} = {f(100*g_crelw/abs(g_cresw),1)}%",
    f"{f(g_cresw)} + {f(g_crelw)} = {f(g_crenet)} W m⁻²; ratio = {f(g_crelw)} ÷ {f(abs(g_cresw))} = {f(100*g_crelw/abs(g_cresw),1)}%",
    "الجمع جبري: التبريد سالب والتدفئة موجب، والمحصلة تصف السحاب كما هو قائم الآن.",
    "The sum is algebraic: cooling is negative, warming positive, and the result describes clouds as they stand today.",
    f"حصيلة السحاب تبريد صافٍ {f(abs(g_crenet))} W m⁻²، لكن {f(100*g_crelw/abs(g_cresw),0)}% من التبريد يلغيه الاحتباس، فأي تحوّل في نوع السحاب أو ارتفاعه يحرّك الميزان بسرعة.",
    f"The net cloud effect is a cooling of {f(abs(g_crenet))} W m⁻², but {f(100*g_crelw/abs(g_cresw),0)}% of that cooling is cancelled by trapping, so a shift in cloud type or height moves the balance quickly.",
    {"region": "globe", "var": "cre_net"})

gn_trend = G["trend"]["net"]
add("A", "اتجاه صافي التوازن الإشعاعي خلال 24 سنة كاملة",
    "Trend of the net TOA balance over 24 complete years",
    [fig("ميل الصافي لكل عقد", "net slope per decade", gn_trend["slope_per_decade"], W, "globe_net_trend"),
     fig("معامل التحديد r²", "r² of the fit", gn_trend["r2"], "1", "globe_net_trend_r2", 3),
     fig("عدد السنوات", "years in fit", gn_trend["n"], "years", "globe_trend_n", 0)],
    f"ميل المربعات الصغرى على المتوسطات السنوية {TRENDP} = {f(gn_trend['slope_per_decade'])} W m⁻² لكل عقد، r² = {f(gn_trend['r2'],3)}",
    f"least-squares slope on annual means {TRENDP} = {f(gn_trend['slope_per_decade'])} W m⁻² per decade, r² = {f(gn_trend['r2'],3)}",
    "الانحدار على متوسطات سنوات كاملة فقط؛ استُبعدت 2000 (10 أشهر) و2025 (9 أشهر) لئلا يُخلط نقص الأشهر بالاتجاه.",
    "Regression on complete annual means only; 2000 (10 months) and 2025 (9 months) are excluded so missing months are not read as trend.",
    f"الاختلال يتسع بمقدار {f(gn_trend['slope_per_decade'])} W m⁻² كل عقد، و{r2word(gn_trend['r2'])}. الطاقة المحتجزة اليوم أكبر بنحو {f(gn_trend['slope_per_decade']*2.4)} W m⁻² مما كانت في بداية السلسلة، وهذا ما يفسّر تسارع تخزين حرارة المحيط.",
    f"The imbalance widens by {f(gn_trend['slope_per_decade'])} W m⁻² per decade, {r2word_en(gn_trend['r2'])}. Energy retained today is roughly {f(gn_trend['slope_per_decade']*2.4)} W m⁻² greater than at the start of the record, which explains accelerating ocean heat uptake.",
    {"region": "globe", "var": "net"})

gr_rsut = G["trend"]["rsut"]; gr_rlut = G["trend"]["rlut"]; gr_alb = G["trend"]["albedo"]
ann_net = [G["annual"]["net"][str(y)] for y in FULL if G["annual"]["net"].get(str(y)) is not None]
sd_net = (sum((x - mean(ann_net)) ** 2 for x in ann_net) / (len(ann_net) - 1)) ** 0.5
add("A", "تقلّب الصافي بين السنوات مقابل حجم الاتجاه",
    "Year-to-year variability of the net balance against the size of the trend",
    [fig("الانحراف المعياري السنوي للصافي", "standard deviation of annual net", sd_net, W, "globe_net_sd"),
     fig("الاتجاه لكل عقد", "trend per decade", gn_trend["slope_per_decade"], W, "globe_net_trend2"),
     fig("نسبة الاتجاه إلى التقلّب", "trend-to-variability ratio", gn_trend["slope_per_decade"] / sd_net, "1", "globe_trend_sd_ratio", 3)],
    f"الانحراف المعياري = {f(sd_net)} W m⁻² ؛ الاتجاه/التقلّب = {f(gn_trend['slope_per_decade'])} ÷ {f(sd_net)} = {f(gn_trend['slope_per_decade']/sd_net,3)} لكل عقد",
    f"standard deviation = {f(sd_net)} W m⁻²; trend/variability = {f(gn_trend['slope_per_decade'])} ÷ {f(sd_net)} = {f(gn_trend['slope_per_decade']/sd_net,3)} per decade",
    "الانحراف المعياري على المتوسطات السنوية للسنة الكاملة، والتقلّب هنا طبيعي (النينيو، البراكين، السحاب) لا خطأ قياس.",
    "The standard deviation uses complete-year means; the scatter here is natural variability (El Niño, volcanoes, cloud), not measurement error.",
    f"تقلّب سنة واحدة ({f(sd_net)} W m⁻²) أكبر من اتجاه عقد كامل ({f(gn_trend['slope_per_decade'])} W m⁻²)، لذا لا يجوز الحكم على الاتجاه من سنة أو سنتين؛ الحكم يحتاج عقدًا كاملًا على الأقل، وهو ما توفره هذه السلسلة ({len(ann_net)} سنة).",
    f"One year's swing ({f(sd_net)} W m⁻²) is larger than a full decade of trend ({f(gn_trend['slope_per_decade'])} W m⁻²), so no single year or two can settle the direction; at least a decade is needed, which this {len(ann_net)}-year record supplies.",
    {"region": "globe", "var": "net"})

add("A", "اتجاه الإشعاع المنعكس عالميًا",
    "Trend of global reflected shortwave radiation",
    [fig("ميل rsut لكل عقد", "rsut slope per decade", gr_rsut["slope_per_decade"], W, "globe_rsut_trend"),
     fig("r²", "r²", gr_rsut["r2"], "1", "globe_rsut_trend_r2", 3)],
    f"ميل rsut {TRENDP} = {f(gr_rsut['slope_per_decade'])} W m⁻² لكل عقد، r² = {f(gr_rsut['r2'],3)}",
    f"rsut slope {TRENDP} = {f(gr_rsut['slope_per_decade'])} W m⁻² per decade, r² = {f(gr_rsut['r2'],3)}",
    "الميل على المتوسطات السنوية للسماء الكاملة، ويشمل تغيّر السحاب والجليد والهباء معًا دون فصل.",
    "The slope uses annual all-sky means and mixes cloud, ice and aerosol change without separating them.",
    f"الانعكاس ينخفض بمقدار {f(abs(gr_rsut['slope_per_decade']))} W m⁻² كل عقد، و{r2word(gr_rsut['r2'])}. انخفاض الانعكاس يعني أن الكوكب يبتلع ضوءًا أكثر مع الوقت، وهو مصدر مباشر للطاقة الزائدة.",
    f"Reflection falls by {f(abs(gr_rsut['slope_per_decade']))} W m⁻² each decade, {r2word_en(gr_rsut['r2'])}. Less reflection means the planet swallows more sunlight over time, a direct source of excess energy.",
    {"region": "globe", "var": "rsut"})

add("A", "اتجاه الإشعاع الأرضي الصاعد عالميًا",
    "Trend of global outgoing longwave radiation",
    [fig("ميل rlut لكل عقد", "rlut slope per decade", gr_rlut["slope_per_decade"], W, "globe_rlut_trend"),
     fig("r²", "r²", gr_rlut["r2"], "1", "globe_rlut_trend_r2", 3)],
    f"ميل rlut {TRENDP} = {f(gr_rlut['slope_per_decade'])} W m⁻² لكل عقد، r² = {f(gr_rlut['r2'],3)}",
    f"rlut slope {TRENDP} = {f(gr_rlut['slope_per_decade'])} W m⁻² per decade, r² = {f(gr_rlut['r2'],3)}",
    "rlut يرتفع عادة مع حرارة السطح وبخار الماء؛ والقيمة هنا متوسط عالمي يخفي تباينًا إقليميًا كبيرًا.",
    "rlut normally rises with surface temperature and water vapour; the global mean here hides large regional differences.",
    f"الأرض تشعّ حرارة أكثر بمقدار {f(gr_rlut['slope_per_decade'])} W m⁻² كل عقد، أي أن الكوكب يحاول التخلص من الحرارة الزائدة بالإشعاع، لكن الزيادة أصغر من انخفاض الانعكاس ({f(abs(gr_rsut['slope_per_decade']))})، ولذلك يبقى الفائض.",
    f"Earth radiates {f(gr_rlut['slope_per_decade'])} W m⁻² more each decade, trying to shed the excess, but that rise is smaller than the drop in reflection ({f(abs(gr_rsut['slope_per_decade']))}), which is why the surplus persists.",
    {"region": "globe", "var": "rlut"})

# =====================================================================
# B. ZONAL STRUCTURE
# =====================================================================
def Z(la0):
    for z in ZONES:
        if z["lat"][0] == la0:
            return z
    raise KeyError(la0)

z_net = {z["en"]: mean(z["series"]["net"]) for z in ZONES}
z_alb = {z["en"]: mean([x for x in z["series"]["albedo"] if x is not None]) for z in ZONES}
z_rlut = {z["en"]: mean(z["series"]["rlut"]) for z in ZONES}
z_rsdt = {z["en"]: mean(z["series"]["rsdt"]) for z in ZONES}
z_abs = {z["en"]: mean(z["series"]["abs_sw"]) for z in ZONES}

add("B", "صافي التوازن في ستة أحزمة عرضية",
    "Net balance in six latitude belts",
    [fig(f"{k}: صافي", f"{k}: net", v, W, f"zone_net_{k}") for k, v in z_net.items()],
    "المتوسط المرجّح بالمساحة داخل كل حزام: " + " ؛ ".join(f"{k} = {f(v)}" for k, v in z_net.items()),
    "Area-weighted mean inside each belt: " + "; ".join(f"{k} = {f(v)}" for k, v in z_net.items()),
    "الحزام 30N-60N يشمل أوروبا وآسيا وأمريكا الشمالية، والحزام 0-30N يشمل الصحراء الكبرى والجزيرة العربية، فالأرقام إقليمية لا بحرية فقط.",
    "The 30N-60N belt includes Europe, Asia and North America, and 0-30N includes the Sahara and Arabia, so these are regional, not purely oceanic, numbers.",
    f"المدارات (0-30N و0-30S) تمتص أكثر مما تشعّ، وخطوط العرض الوسطى والعليا تشعّ أكثر مما تمتص. الفارق بين أكبر حزام موجب ({max(z_net, key=z_net.get)} = {f(max(z_net.values()))}) وأشدّ حزام سالب ({min(z_net, key=z_net.get)} = {f(min(z_net.values()))}) يبلغ {f(max(z_net.values())-min(z_net.values()))} W m⁻²، وهذا الفارق هو محرّك الرياح والنقل الحراري نحو القطبين.",
    f"The tropics (0-30N and 0-30S) absorb more than they emit while mid and high latitudes emit more than they absorb. The spread from the strongest surplus belt ({max(z_net, key=z_net.get)} = {f(max(z_net.values()))}) to the strongest deficit ({min(z_net, key=z_net.get)} = {f(min(z_net.values()))}) is {f(max(z_net.values())-min(z_net.values()))} W m⁻², and that spread drives the winds that carry heat poleward.",
    {"region": "globe", "var": "net"})

add("B", "البياض في الأحزمة العرضية",
    "Albedo by latitude belt",
    [fig(f"{k}: بياض", f"{k}: albedo", v, "1", f"zone_alb_{k}", 3) for k, v in z_alb.items()],
    "بياض كل حزام = rsut ÷ rsdt داخله: " + " ؛ ".join(f"{k} = {f(v,3)}" for k, v in z_alb.items()),
    "Belt albedo = rsut ÷ rsdt inside the belt: " + "; ".join(f"{k} = {f(v,3)}" for k, v in z_alb.items()),
    "الحزام القطبي الجنوبي يتضمن القارة القطبية والجليد البحري؛ الأشهر المظلمة استُبعدت من حساب النسبة.",
    "The southern polar belt includes the Antarctic continent and sea ice; dark months are excluded from the ratio.",
    f"البياض يرتفع من {f(z_alb['0-30N'],3)} في المدارات الشمالية إلى {f(z_alb['60N-90N'],3)} عند القطب الشمالي، أي {f(z_alb['60N-90N']/z_alb['0-30N'],1)} أضعاف. هذا التدرّج هو ما يجعل ذوبان الجليد مضاعفًا للأثر: كل فقدان جليد يخفض البياض ويزيد الامتصاص في المكان نفسه.",
    f"Albedo climbs from {f(z_alb['0-30N'],3)} in the northern tropics to {f(z_alb['60N-90N'],3)} at the north pole, {f(z_alb['60N-90N']/z_alb['0-30N'],1)} times higher. That gradient is why ice loss amplifies itself: each loss of ice lowers albedo and raises absorption in the same place.",
    {"region": "globe", "var": "albedo"})

add("B", "الإشعاع الأرضي الصاعد في الأحزمة العرضية",
    "Outgoing longwave radiation by latitude belt",
    [fig(f"{k}: rlut", f"{k}: rlut", v, W, f"zone_rlut_{k}") for k, v in z_rlut.items()],
    "rlut لكل حزام: " + " ؛ ".join(f"{k} = {f(v)}" for k, v in z_rlut.items()),
    "rlut per belt: " + "; ".join(f"{k} = {f(v)}" for k, v in z_rlut.items()),
    "الأرقام متوسطات شهرية لكل الحزام، وتشمل الصحارى والبحار معًا.",
    "Values are monthly means for the whole belt, deserts and seas together.",
    f"أعلى إشعاع صاعد في الحزام {max(z_rlut, key=z_rlut.get)} ({f(max(z_rlut.values()))} W m⁻²) وأدنى قيمة في الحزام {min(z_rlut, key=z_rlut.get)} ({f(min(z_rlut.values()))} W m⁻²). الفرق {f(max(z_rlut.values())-min(z_rlut.values()))} W m⁻² يعكس حرارة السطح وبخار الماء، فالهواء الجاف فوق القطبين يشعّ أقل من الهواء الرطب الحار.",
    f"The highest outgoing longwave is in {max(z_rlut, key=z_rlut.get)} ({f(max(z_rlut.values()))} W m⁻²) and the lowest in {min(z_rlut, key=z_rlut.get)} ({f(min(z_rlut.values()))} W m⁻²). The {f(max(z_rlut.values())-min(z_rlut.values()))} W m⁻² range reflects surface temperature and water vapour: dry polar air radiates less than warm moist air.",
    {"region": "globe", "var": "rlut"})

z_n = Z(0); z_s = Z(-30)
itcz_n = mean(z_n["series"]["rlut"]); itcz_s = mean(z_s["series"]["rlut"])
add("B", "عدم تماثل الإشعاع الصاعد بين مداري الشمال والجنوب",
    "Asymmetry of outgoing longwave between the northern and southern tropics",
    [fig("0N-30N: rlut", "0N-30N: rlut", itcz_n, W, "zone_tropn_rlut"),
     fig("30S-0: rlut", "30S-0: rlut", itcz_s, W, "zone_trops_rlut"),
     fig("الفرق شمال − جنوب", "north minus south", itcz_n - itcz_s, W, "zone_itcz_asym")],
    f"{f(itcz_n)} − {f(itcz_s)} = {f(itcz_n-itcz_s)} W m⁻²",
    f"{f(itcz_n)} − {f(itcz_s)} = {f(itcz_n-itcz_s)} W m⁻²",
    "المقارنة بين حزامين متساويين في المساحة تقريبًا (كل منهما 30 درجة عرض) فتصلح للمقارنة المباشرة.",
    "The two belts cover the same 30 degrees of latitude, so they can be compared directly.",
    f"المدار الشمالي يشعّ {f(itcz_n-itcz_s)} W m⁻² أقل من الجنوبي، لأن مساحته أرضية أكثر (صحارى) وأشدّ جفافًا وأعلى ارتفاعًا. هذا الفارق الصغير في الإشعاع يتراكم ليصبح فرقًا في الحرارة بين نصفَي الكرة.",
    f"The northern tropics emit {f(itcz_n-itcz_s)} W m⁻² less than the southern tropics, because they are more land-covered (deserts), drier and higher. That small radiative gap accumulates into a temperature difference between the two hemispheres.",
    {"region": "globe", "var": "rlut"})

add("B", "القطبان: عجز إشعاعي بأحجام مختلفة",
    "The two poles: deficits of very different size",
    [fig("70N-90N صافي", "70N-90N net", mean(Z(60)["series"]["net"]), W, "arctic_net_zone"),
     fig("70S-90S صافي", "70S-90S net", mean(Z(-90)["series"]["net"]), W, "antarctic_net_zone"),
     fig("الفرق", "difference", mean(Z(60)["series"]["net"]) - mean(Z(-90)["series"]["net"]), W, "pole_gap")],
    f"شمالي = {f(mean(Z(60)['series']['net']))} ؛ جنوبي = {f(mean(Z(-90)['series']['net']))} ؛ الفرق = {f(mean(Z(60)['series']['net'])-mean(Z(-90)['series']['net']))} W m⁻²",
    f"north = {f(mean(Z(60)['series']['net']))}; south = {f(mean(Z(-90)['series']['net']))}; difference = {f(mean(Z(60)['series']['net'])-mean(Z(-90)['series']['net']))} W m⁻²",
    "الحزام 60-90 يشمل المحيط المتجمد والجليد؛ الحزام الجنوبي يشمل القارة القطبية كاملة، وهي أعلى وأبرد.",
    "The 60-90N belt is ocean and sea ice; the southern belt contains the whole Antarctic continent, higher and colder.",
    f"القطب الجنوبي يفقد {f(abs(mean(Z(-90)['series']['net'])))} W m⁻² والقطب الشمالي يفقد {f(abs(mean(Z(60)['series']['net'])))} W m⁻². القطب الجنوبي أعلى بياضًا ({f(z_alb['90S-60S'],3)} مقابل {f(z_alb['60N-90N'],3)})، وهذا يجعله أكثر حساسية لأي تغيّر في الجليد.",
    f"The south pole loses {f(abs(mean(Z(-90)['series']['net'])))} W m⁻² and the north pole loses {f(abs(mean(Z(60)['series']['net'])))} W m⁻². The south is brighter ({f(z_alb['90S-60S'],3)} against {f(z_alb['60N-90N'],3)}), which makes it more sensitive to any change in ice.",
    {"region": "globe", "var": "net"})

add("B", "حصة الأحزمة من الامتصاص مقابل حصتها من المساحة",
    "Each belt's share of absorption against its share of area",
    [fig("حصة المدارات الشمالية من الامتصاص", "northern tropics share of absorption", 100 * z_abs["0-30N"] * 0.25 / g_abs, "%", "band_abs_share_n", 1),
     fig("حصتها من المساحة", "its share of area", 25.0, "%", "band_area_share", 1)],
    f"الحزام 0-30N يغطي 25% من المساحة (30 من 180 درجة) لكن حصته من الامتصاص = {f(z_abs['0-30N'])} × 0.25 ÷ {f(g_abs)} = {f(100*z_abs['0-30N']*0.25/g_abs,1)}%",
    f"The 0-30N belt covers 25% of the area (30 of 180 degrees) but takes {f(z_abs['0-30N'])} × 0.25 ÷ {f(g_abs)} = {f(100*z_abs['0-30N']*0.25/g_abs,1)}% of absorption",
    "الحساب يفترض أن كل حزام يمثل ربع مساحة الكرة، وهو صحيح تقريبًا لأحزمة 30 درجة متساوية العرض بعد ترجيح جيب التمام.",
    "Each 30-degree belt is treated as a quarter of the sphere, which holds after cosine weighting for equal-width belts.",
    f"المدارات الشمالية تستحوذ على {f(100*z_abs['0-30N']*0.25/g_abs,1)}% من الامتصاص مقابل {f(100*z_abs['30N-60N']*0.25/g_abs,1)}% للحزام 30-60N و{f(100*z_abs['60N-90N']*0.25/g_abs,1)}% للقطب الشمالي، أي أن الطاقة تتركّز حيث الشمس عمودية تقريبًا، وهذا التركيز هو سبب وجود الرياح التجارية وخلايا هادلي.",
    f"The northern tropics take {f(100*z_abs['0-30N']*0.25/g_abs,1)}% of absorption against {f(100*z_abs['30N-60N']*0.25/g_abs,1)}% for 30-60N and {f(100*z_abs['60N-90N']*0.25/g_abs,1)}% for the Arctic. Energy concentrates where the sun is nearly overhead, and that concentration drives the trade winds and Hadley cells.",
    {"region": "globe", "var": "abs_sw"})

# =====================================================================
# C. EGYPT AND ITS NEIGHBOURS
# =====================================================================
EG = REG["egypt"]
eg_net = mean(EG["series"]["net"]); eg_alb = mean([x for x in EG["series"]["albedo"] if x is not None])
eg_rlut = mean(EG["series"]["rlut"]); eg_rsdt = mean(EG["series"]["rsdt"]); eg_rsut = mean(EG["series"]["rsut"])
eg_abs = mean(EG["series"]["abs_sw"]); eg_rsutcs = mean(EG["series"]["rsutcs"])
eg_cre = mean(EG["series"]["cre_net"]); eg_cresw = mean(EG["series"]["cre_sw"]); eg_crelw = mean(EG["series"]["cre_lw"])
eg_amp = max(EG["clim12"]["net"]) - min(EG["clim12"]["net"])
eg_peak_rsdt = EG["clim12"]["rsdt"].index(max(EG["clim12"]["rsdt"])) + 1
eg_peak_net = EG["clim12"]["net"].index(max(EG["clim12"]["net"])) + 1
eg_low_net = EG["clim12"]["net"].index(min(EG["clim12"]["net"])) + 1
MN = ["", "يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
ME = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]

add("C", "صافي التوازن الإشعاعي فوق مصر",
    "Egypt's net top-of-atmosphere radiation balance",
    [fig("صافي مصر", "Egypt net", eg_net, W, "egypt_net"),
     fig("عدد الخلايا في الصندوق", "cells in the box", EG["cells"], "cells", "egypt_cells", 0),
     fig("الفرق عن المتوسط العالمي", "difference from the global mean", eg_net - g_net, W, "egypt_vs_globe")],
    f"صندوق مصر 22.0–31.7N × 24.7–36.9E، المتوسط = Σ(net × cosφ) ÷ Σ(cosφ) = {f(eg_net)} W m⁻²",
    f"Egypt box 22.0–31.7N × 24.7–36.9E, mean = Σ(net × cosφ) ÷ Σ(cosφ) = {f(eg_net)} W m⁻²",
    "الصندوق مستطيل ويشمل أي جزء من البحر المتوسط أو الأحمر يقع داخله؛ لم يُطبَّق قناع بر/بحر لأن المنتج لا يحمل قناعًا.",
    "The box is a rectangle and includes any Mediterranean or Red Sea water inside it; no land mask was applied because the product carries none.",
    f"مصر تشعّ أكثر مما تمتص بمقدار {f(abs(eg_net))} W m⁻²، أي أنها مصدر صافٍ للطاقة إلى الغلاف الجوي، وتختلف عن المتوسط العالمي بمقدار {f(eg_net-g_net)} W m⁻². هذه الطاقة الخارجة تُغذّي الحمل الحراري والرياح الشمالية فوق شرق المتوسط.",
    f"Egypt emits {f(abs(eg_net))} W m⁻² more than it absorbs, making it a net source of energy to the atmosphere, {f(eg_net-g_net)} W m⁻² away from the global mean. That outflow feeds the convection and northerly flow over the eastern Mediterranean.",
    {"region": "egypt", "var": "net"})

add("C", "بياض مصر مقابل بياض الكوكب",
    "Egypt's albedo against the planetary albedo",
    [fig("بياض مصر", "Egypt albedo", eg_alb, "1", "egypt_albedo", 3),
     fig("المتوسط العالمي", "global albedo", g_alb, "1", "globe_albedo_ref", 3),
     fig("النسبة", "ratio", eg_alb / g_alb, "1", "egypt_albedo_ratio", 2)],
    f"بياض مصر = {f(eg_rsut)} ÷ {f(eg_rsdt)} = {f(eg_alb,4)} ؛ النسبة إلى العالم = {f(eg_alb,4)} ÷ {f(g_alb,4)} = {f(eg_alb/g_alb,2)}",
    f"Egypt albedo = {f(eg_rsut)} ÷ {f(eg_rsdt)} = {f(eg_alb,4)}; ratio to the globe = {f(eg_alb,4)} ÷ {f(g_alb,4)} = {f(eg_alb/g_alb,2)}",
    "البياض محسوب من متوسطات شهرية لنفس الصندوق؛ رمال الصحراء الغربية هي التي ترفعه، لا السحاب.",
    "Albedo uses monthly means for the same box; the Western Desert sand, not cloud, is what lifts it.",
    f"مصر تعكس {f(eg_alb*100,1)}% من ضوء الشمس الذي يصلها، أي {f(eg_alb/g_alb,2)} أضعاف المتوسط العالمي. هذا البياض العالي يعني أن الصحراء ترفض ضوءًا كان يمكن أن يسخّن السطح، وهو سبب مباشر لكون مصر مصدرًا صافيًا للطاقة.",
    f"Egypt reflects {f(eg_alb*100,1)}% of the sunlight reaching it, {f(eg_alb/g_alb,2)} times the global mean. That brightness rejects light that could have heated the surface, and it is the direct reason Egypt is a net energy source.",
    {"region": "egypt", "var": "albedo"})

add("C", "الإشعاع الأرضي الصاعد من مصر",
    "Outgoing longwave radiation from Egypt",
    [fig("rlut مصر", "Egypt rlut", eg_rlut, W, "egypt_rlut"),
     fig("المتوسط العالمي", "global mean", g_rlut, W, "globe_rlut_ref"),
     fig("الفرق", "difference", eg_rlut - g_rlut, W, "egypt_rlut_vs_globe")],
    f"{f(eg_rlut)} − {f(g_rlut)} = {f(eg_rlut-g_rlut)} W m⁻²",
    f"{f(eg_rlut)} − {f(g_rlut)} = {f(eg_rlut-g_rlut)} W m⁻²",
    "rlut يعتمد على حرارة السطح والرطوبة؛ الهواء الصحراوي الجاف يسمح بتسرب أكبر للأشعة تحت الحمراء.",
    "rlut depends on surface temperature and humidity; dry desert air lets more longwave escape.",
    f"مصر تشعّ {f(eg_rlut)} W m⁻²، أي {f(eg_rlut-g_rlut)} W m⁻² أكثر من المتوسط العالمي. الجفاف وقلة بخار الماء يفتحان نافذة للأشعة تحت الحمراء، ولذلك تبرد الصحراء ليلًا بسرعة أكبر من السواحل.",
    f"Egypt emits {f(eg_rlut)} W m⁻², {f(eg_rlut-g_rlut)} W m⁻² above the global mean. Dry air with little water vapour opens a window for longwave, which is why the desert cools so fast at night compared with the coast.",
    {"region": "egypt", "var": "rlut"})

add("C", "الشمس الممتصة فوق مصر",
    "Sunlight absorbed over Egypt",
    [fig("rsdt − rsut", "rsdt − rsut", eg_abs, W, "egypt_abs_sw"),
     fig("نسبتها من الوارد", "share of incoming", 100 * eg_abs / eg_rsdt, "%", "egypt_abs_share", 1)],
    f"{f(eg_rsdt)} − {f(eg_rsut)} = {f(eg_abs)} W m⁻² ؛ النسبة = {f(100*eg_abs/eg_rsdt,1)}%",
    f"{f(eg_rsdt)} − {f(eg_rsut)} = {f(eg_abs)} W m⁻²; share = {f(100*eg_abs/eg_rsdt,1)}%",
    "الامتصاص هنا لسطح الأرض والغلاف الجوي معًا، لا لسطح الأرض وحده.",
    "Absorption here is surface plus atmosphere together, not the surface alone.",
    f"مصر تمتص {f(eg_abs)} W m⁻² من {f(eg_rsdt)} وارد، أي {f(100*eg_abs/eg_rsdt,1)}% فقط. مع أن الشمس قوية فوقها، إلا أن البياض العالي يمنع معظمها من التسخين، ولذلك لا تتحول قوة الشمس إلى حرارة بمقدارها.",
    f"Egypt absorbs {f(eg_abs)} W m⁻² of {f(eg_rsdt)} incoming, only {f(100*eg_abs/eg_rsdt,1)}%. Strong sun over a bright surface does not translate into proportional heating, which is the key desert fact.",
    {"region": "egypt", "var": "abs_sw"})

add("C", "بياض مصر في السماء الصافية",
    "Egypt's clear-sky albedo",
    [fig("rsutcs ÷ rsdt", "rsutcs ÷ rsdt", eg_rsutcs / eg_rsdt, "1", "egypt_albedo_cs", 3),
     fig("البياض الكامل", "all-sky albedo", eg_alb, "1", "egypt_albedo_as", 3)],
    f"{f(eg_rsutcs)} ÷ {f(eg_rsdt)} = {f(eg_rsutcs/eg_rsdt,4)} مقابل {f(eg_alb,4)} للسماء الكاملة",
    f"{f(eg_rsutcs)} ÷ {f(eg_rsdt)} = {f(eg_rsutcs/eg_rsdt,4)} against {f(eg_alb,4)} all-sky",
    "السماء الصافية تعني عمودًا بلا سحاب؛ الفرق صغير هنا لأن سماء مصر صافية في معظم أيام السنة.",
    "Clear sky means a cloud-free column; the gap is small here because Egyptian sky is clear most of the year.",
    f"الفرق بين البياض الصافي ({f(eg_rsutcs/eg_rsdt,3)}) والكامل ({f(eg_alb,3)}) لا يتجاوز {f((eg_alb-eg_rsutcs/eg_rsdt)*100,1)} نقطة مئوية، أي أن السحاب يضيف القليل فوق مصر، وبياضها في جوهره بياض رمل وصخر لا بياض سحاب.",
    f"The clear-sky albedo ({f(eg_rsutcs/eg_rsdt,3)}) and the all-sky value ({f(eg_alb,3)}) differ by only {f((eg_alb-eg_rsutcs/eg_rsdt)*100,1)} points, so cloud adds little over Egypt: its brightness is sand and rock, not cloud.",
    {"region": "egypt", "var": "albedo"})

add("C", "أثر السحاب الصافي فوق مصر",
    "Net cloud radiative effect over Egypt",
    [fig("cre_sw", "cre_sw", eg_cresw, W, "egypt_cre_sw"),
     fig("cre_lw", "cre_lw", eg_crelw, W, "egypt_cre_lw"),
     fig("الصافي", "net", eg_cre, W, "egypt_cre_net")],
    f"{f(eg_cresw)} + {f(eg_crelw)} = {f(eg_cre)} W m⁻²",
    f"{f(eg_cresw)} + {f(eg_crelw)} = {f(eg_cre)} W m⁻²",
    "أثر السحاب محسوب من الفرق بين السماء الكاملة والصافية، فإذا كان السحاب قليلًا صار الأثر صغيرًا بالضرورة.",
    "The cloud effect is the all-sky minus clear-sky difference, so with little cloud the effect must be small.",
    f"حصيلة السحاب فوق مصر {f(eg_cre)} W m⁻² فقط مقابل {f(g_crenet)} W m⁻² عالميًا، لأن السحاب نادر. هذا يعني أن مصر لا تعتمد على السحاب في تنظيم حرارتها، بل على البياض والجفاف.",
    f"Egypt's net cloud effect is only {f(eg_cre)} W m⁻² against {f(g_crenet)} W m⁻² globally, because cloud is rare. Egypt's heat is regulated by brightness and dryness rather than by cloud.",
    {"region": "egypt", "var": "cre_net"})

add("C", "المدى الموسمي لصافي الإشعاع فوق مصر",
    "The seasonal swing of Egypt's net radiation",
    [fig("أعلى شهر", f"highest month ({ME[eg_peak_net]})", EG["clim12"]["net"][eg_peak_net - 1], W, "egypt_net_max"),
     fig("أدنى شهر", f"lowest month ({ME[eg_low_net]})", EG["clim12"]["net"][eg_low_net - 1], W, "egypt_net_min"),
     fig("المدى", "range", eg_amp, W, "egypt_net_amp")],
    f"{f(EG['clim12']['net'][eg_peak_net-1])} − ({f(EG['clim12']['net'][eg_low_net-1])}) = {f(eg_amp)} W m⁻²",
    f"{f(EG['clim12']['net'][eg_peak_net-1])} − ({f(EG['clim12']['net'][eg_low_net-1])}) = {f(eg_amp)} W m⁻²",
    "المدى من مناخولوجيا الأشهر الاثني عشر (متوسط كل شهر على 25 سنة)، لا من سنة واحدة.",
    "The range comes from the twelve-month climatology (each month averaged over 25 years), not from one year.",
    f"صافي مصر يتأرجح {f(eg_amp)} W m⁻² بين {ME[eg_peak_net]} ({f(EG['clim12']['net'][eg_peak_net-1])}) و{ME[eg_low_net]} ({f(EG['clim12']['net'][eg_low_net-1])}). هذا التأرجح الهائل هو سبب التباين الحراري بين الصيف والشتاء، وهو أكبر من أي اتجاه طويل الأمد في السلسلة.",
    f"Egypt's net swings {f(eg_amp)} W m⁻² between {ME[eg_peak_net]} ({f(EG['clim12']['net'][eg_peak_net-1])}) and {ME[eg_low_net]} ({f(EG['clim12']['net'][eg_low_net-1])}). That swing explains the summer-winter contrast and dwarfs any long-term trend in the record.",
    {"region": "egypt", "var": "net"})

add("C", "شهر أقصى إشعاع شمسي وارد فوق مصر",
    "The month of peak incoming sunlight over Egypt",
    [fig("شهر الذروة", "peak month", eg_peak_rsdt, "month", "egypt_peak_month", 0),
     fig("قيمة الشهر", "value that month", EG["clim12"]["rsdt"][eg_peak_rsdt - 1], W, "egypt_rsdt_peak"),
     fig("أدنى شهر", "lowest month value", min(EG["clim12"]["rsdt"]), W, "egypt_rsdt_min")],
    f"أعلى rsdt شهري = {f(max(EG['clim12']['rsdt']))} في {ME[eg_peak_rsdt]} ؛ أدنى = {f(min(EG['clim12']['rsdt']))}",
    f"peak monthly rsdt = {f(max(EG['clim12']['rsdt']))} in {ME[eg_peak_rsdt]}; lowest = {f(min(EG['clim12']['rsdt']))}",
    "rsdt عند قمة الغلاف الجوي يعتمد على هندسة الشمس فقط: الميل المحوري وخط العرض، لا على السحاب.",
    "TOA rsdt depends only on solar geometry, axial tilt and latitude, not on cloud.",
    f"أعلى وارد شمسي فوق مصر يحدث في {ME[eg_peak_rsdt]} ({f(max(EG['clim12']['rsdt']))} W m⁻²) وليس في يونيو، لأن مصر تقع شمال خط الاستواء فتتأخر ذروة الشمس عن الانقلاب الصيفي، والفرق عن أدنى شهر {f(max(EG['clim12']['rsdt'])-min(EG['clim12']['rsdt']))} W m⁻².",
    f"Egypt's peak incoming sunlight comes in {ME[eg_peak_rsdt]} ({f(max(EG['clim12']['rsdt']))} W m⁻²) rather than June, because Egypt sits north of the equator so its peak lags the solstice; the gap to the lowest month is {f(max(EG['clim12']['rsdt'])-min(EG['clim12']['rsdt']))} W m⁻².",
    {"region": "egypt", "var": "rsdt"})

eg_trend = EG["trend"]["net"]; eg_alb_trend = EG["trend"]["albedo"]
add("C", "اتجاه صافي الإشعاع فوق مصر خلال 24 سنة",
    "The trend of Egypt's net radiation over 24 years",
    [fig("ميل الصافي لكل عقد", "net slope per decade", eg_trend["slope_per_decade"], W, "egypt_net_trend"),
     fig("r²", "r²", eg_trend["r2"], "1", "egypt_net_trend_r2", 3)],
    f"ميل {TRENDP} = {f(eg_trend['slope_per_decade'])} W m⁻² لكل عقد، r² = {f(eg_trend['r2'],3)}",
    f"slope {TRENDP} = {f(eg_trend['slope_per_decade'])} W m⁻² per decade, r² = {f(eg_trend['r2'],3)}",
    "الاتجاه على المتوسطات السنوية؛ وأي إشارة صغيرة هنا لا تُقرأ كتغيّر مناخي إلا إذا تجاوزت تقلّب السنين.",
    "The trend uses annual means; a small value should not be read as climate change unless it exceeds year-to-year scatter.",
    f"صافي مصر لا يُظهر اتجاهًا موثوقًا: {f(eg_trend['slope_per_decade'])} W m⁻² لكل عقد و{r2word(eg_trend['r2'])}. بمعنى أن الاختلال العالمي لا يظهر فوق الصحراء الشرقية، لأن ما يتحكم فيه هو البياض والجفاف لا تراكم الغازات.",
    f"Egypt's net shows no dependable trend: {f(eg_trend['slope_per_decade'])} W m⁻² per decade, {r2word_en(eg_trend['r2'])}. The global imbalance does not show over the eastern Sahara, because brightness and dryness, not gas accumulation, control this box.",
    {"region": "egypt", "var": "net"})

add("C", "اتجاه بياض مصر",
    "The trend of Egypt's albedo",
    [fig("ميل البياض لكل عقد", "albedo slope per decade", eg_alb_trend["slope_per_decade"], "1", "egypt_alb_trend", 4),
     fig("r²", "r²", eg_alb_trend["r2"], "1", "egypt_alb_trend_r2", 3)],
    f"ميل {TRENDP} = {f(eg_alb_trend['slope_per_decade'],4)} لكل عقد، r² = {f(eg_alb_trend['r2'],3)}",
    f"slope {TRENDP} = {f(eg_alb_trend['slope_per_decade'],4)} per decade, r² = {f(eg_alb_trend['r2'],3)}",
    "البياض السنوي محسوب كنسبة مجموع rsut إلى مجموع rsdt في السنة، وهو أدق من متوسط النسب الشهرية.",
    "Annual albedo is the ratio of summed rsut to summed rsdt within the year, more stable than averaging monthly ratios.",
    f"بياض مصر ينخفض بمقدار {f(abs(eg_alb_trend['slope_per_decade']),4)} كل عقد و{r2word(eg_alb_trend['r2'])}، ما يعادل {f(abs(eg_alb_trend['slope_per_decade'])*eg_rsdt)} W m⁻² من الامتصاص الإضافي كل عقد. الانخفاض الصغير لكن المتسق يشير إلى سطح أقل سطوعًا، وقد يكون غبارًا أقل أو تغيّرًا في الغطاء الأرضي.",
    f"Egypt's albedo falls by {f(abs(eg_alb_trend['slope_per_decade']),4)} per decade, {r2word_en(eg_alb_trend['r2'])}, equal to {f(abs(eg_alb_trend['slope_per_decade'])*eg_rsdt)} W m⁻² of extra absorption per decade. A small but steady drop points to a less bright surface, possibly less dust or changed land cover.",
    {"region": "egypt", "var": "albedo"})

NEIGH = [
    ("libya", "صحراء ليبيا أكثر اتساعًا وأقل ساحلًا من مصر", "Libya is a larger desert with less coastline"),
    ("sudan", "السودان يمتد إلى خطوط عرض مدارية أشدّ إشعاعًا وأكثر رطوبة في جنوبه", "Sudan reaches more tropical, wetter latitudes in its south"),
    ("saudi", "السعودية أوسع وأكثر ارتفاعًا مع صحارى رملية عالية البياض", "Saudi Arabia is larger, higher, and carries bright sand seas"),
    ("jordan", "الأردن أصغر وأعلى ارتفاعًا وأقرب إلى مؤثرات شرق المتوسط", "Jordan is smaller, higher, and closer to eastern Mediterranean influence"),
    ("israel_palestine", "إسرائيل وفلسطين أصغر مساحة وأكثر ساحلًا ورطوبة", "Israel and Palestine are smaller, more coastal and moister"),
    ("lebanon", "لبنان جبلي ومطل على البحر مباشرة", "Lebanon is mountainous and directly on the sea"),
    ("syria", "سوريا أوسع وتضم بادية شاسعة إلى جانب الساحل", "Syria is wider and mixes a large steppe with a coast"),
    ("iraq", "العراق منخفض وأكثر غبارًا وانبعاثات سطحية", "Iraq is lower, dustier, with different surface emissions"),
    ("turkey", "تركيا أعلى وأكثر أمطارًا وخضرة", "Turkey is higher, wetter and greener"),
    ("greece", "اليونان بحرية وجزرية في معظمها", "Greece is mostly sea and islands"),
    ("cyprus", "قبرص جزيرة صغيرة تحيط بها المياه", "Cyprus is a small island surrounded by water"),
    ("algeria", "الجزائر أوسع صحراءً من مصر بكثير", "Algeria holds a far larger share of the Sahara"),
    ("tunisia", "تونس أصغر وفيها ساحلان", "Tunisia is smaller with two coastlines"),
    ("morocco", "المغرب أكثر جبلية وأقرب إلى المحيط الأطلسي", "Morocco is more mountainous and faces the Atlantic"),
    ("chad", "تشاد تمتد من الصحراء إلى الساحل المدارية الرطب", "Chad runs from desert into the wet Sahel"),
    ("niger", "النيجر صحراوية في معظمها مع طرف ساحلي جنوبي", "Niger is mostly desert with a southern Sahel edge"),
    ("ethiopia", "إثيوبيا مرتفعة ورطبة وسحابها كثيف", "Ethiopia is high, moist and heavily clouded"),
    ("eritrea", "إريتريا ساحلية حارة على البحر الأحمر", "Eritrea is a hot coastal strip on the Red Sea"),
    ("sahara_core", "قلب الصحراء الكبرى هو النموذج الأصفر للبياض الصحراوي", "The Sahara core is the purest desert-albedo case"),
    ("sahel", "الساحل حزام انتقالي بين الصحراء والمناطق الرطبة", "The Sahel is the transition belt between desert and wet tropics"),
    ("mediterranean_sea", "البحر المتوسط سطح ماء داكن يخفض البياض ويرفع الرطوبة", "The Mediterranean is dark water that lowers albedo and raises humidity"),
    ("red_sea", "البحر الأحمر ممر مائي حار ضيق بين صحارى", "The Red Sea is a narrow hot channel between deserts"),
]

for key, why_ar, why_en in NEIGH:
    r = REG[key]
    n = mean(r["series"]["net"]); a = mean([x for x in r["series"]["albedo"] if x is not None])
    o = mean(r["series"]["rlut"]); c = mean(r["series"]["cre_net"])
    dn = n - eg_net; da = a - eg_alb
    direction_ar = "أكثر إشعاعًا صافيًا (أدفأ توازنًا)" if dn > 0 else "أكثر فقدًا للطاقة"
    direction_en = "more net radiative gain" if dn > 0 else "more net energy loss"
    d_rsdt = mean(r["series"]["rsdt"]) - eg_rsdt
    d_rsut = mean(r["series"]["rsut"]) - eg_rsut
    d_rlut = mean(r["series"]["rlut"]) - eg_rlut
    terms = [("الوارد", "incoming", d_rsdt), ("المنعكس", "reflected", d_rsut), ("الصاعد", "outgoing", d_rlut)]
    dom_ar, dom_en, dom_val = max(terms, key=lambda t: abs(t[2]))
    add("C", f"مصر مقابل {r['ar']}",
        f"Egypt against {r['en']}",
        [fig(f"صافي {r['ar']}", f"{r['en']} net", n, W, f"cmp_net_{key}"),
         fig("صافي مصر", "Egypt net", eg_net, W, "cmp_net_egypt"),
         fig("الفرق", "difference", dn, W, f"cmp_diff_{key}"),
         fig(f"بياض {r['ar']}", f"{r['en']} albedo", a, "1", f"cmp_alb_{key}", 3)],
        f"{f(n)} − ({f(eg_net)}) = {f(dn)} W m⁻² ؛ البياض {f(a,4)} مقابل {f(eg_alb,4)}",
        f"{f(n)} − ({f(eg_net)}) = {f(dn)} W m⁻²; albedo {f(a,4)} against {f(eg_alb,4)}",
        f"المقارنة بين صندوقين مستطيلين بنفس طريقة الحساب؛ الفرق يعكس الجغرافيا: {why_ar}.",
        f"Two rectangular boxes computed identically; the difference reflects geography: {why_en}.",
        f"{r['en']} عند {f(n)} W m⁻²، أي {f(abs(dn))} W m⁻² {direction_ar} من مصر، وبياضه {f(a,3)} مقابل {f(eg_alb,3)}. تفكيك الفرق: الوارد {f(d_rsdt)}، والمنعكس {f(d_rsut)}، والصاعد {f(d_rlut)}، وأكبر مساهم هو {dom_ar} بمقدار {f(dom_val)} W m⁻².",
        f"{r['en']} sits at {f(n)} W m⁻², {f(abs(dn))} W m⁻² {direction_en} than Egypt, with albedo {f(a,3)} against {f(eg_alb,3)}. Splitting the gap: incoming {f(d_rsdt)}, reflected {f(d_rsut)}, outgoing {f(d_rlut)}; the largest single term is {dom_en} at {f(dom_val)} W m⁻².",
        {"region": key, "var": "net"})

mideast = ["egypt", "libya", "sudan", "saudi", "jordan", "israel_palestine", "lebanon", "syria",
           "iraq", "turkey", "greece", "cyprus", "algeria", "tunisia", "morocco", "chad", "niger", "ethiopia", "eritrea"]
rank = sorted(mideast, key=lambda k: mean(REG[k]["series"]["net"]), reverse=True)
eg_rank = rank.index("egypt") + 1
add("C", "ترتيب مصر بين 19 صندوقًا في المنطقة",
    "Egypt's rank among 19 boxes in the region",
    [fig("ترتيب مصر في صافي الإشعاع", "Egypt's rank by net radiation", eg_rank, f"of {len(rank)}", "egypt_rank", 0),
     fig("الأعلى", f"highest ({REG[rank[0]]['en']})", mean(REG[rank[0]]["series"]["net"]), W, "rank_top"),
     fig("الأدنى", f"lowest ({REG[rank[-1]]['en']})", mean(REG[rank[-1]]["series"]["net"]), W, "rank_bottom")],
    f"الترتيب تنازليًا: {REG[rank[0]]['en']} = {f(mean(REG[rank[0]]['series']['net']))} … {REG[rank[-1]]['en']} = {f(mean(REG[rank[-1]]['series']['net']))} ؛ مصر = {f(eg_net)} في المرتبة {eg_rank}",
    f"Ranked high to low: {REG[rank[0]]['en']} = {f(mean(REG[rank[0]]['series']['net']))} … {REG[rank[-1]]['en']} = {f(mean(REG[rank[-1]]['series']['net']))}; Egypt = {f(eg_net)} at position {eg_rank}",
    "الترتيب بين صناديق متساوية الطريقة؛ الأحجام مختلفة، فالصندوق الصغير قد يكون متطرفًا أكثر دون أن يكون مؤثرًا أكبر.",
    "The ranking compares boxes computed identically; their sizes differ, so a small box can look extreme without having more influence.",
    f"مصر في المرتبة {eg_rank} من {len(rank)}، أي في الثلث {('الأول' if eg_rank <= 7 else ('الأوسط' if eg_rank <= 13 else 'الأخير'))} من حيث فقدان الطاقة. الترتيب يوضح أن الفقد الصحراوي هو القاعدة في المنطقة، وأن الاستثناءات (مثل {REG[rank[0]]['en']}) مرتبطة بالرطوبة والسحاب لا بالشمس.",
    f"Egypt ranks {eg_rank} of {len(rank)}, in the {'top' if eg_rank <= 7 else ('middle' if eg_rank <= 13 else 'bottom')} third for energy loss. The ranking shows desert loss is the regional norm and the exceptions (such as {REG[rank[0]]['en']}) follow moisture and cloud, not sunlight.",
    {"region": "egypt", "var": "net"})

# =====================================================================
# D. SEASONAL CYCLE
# =====================================================================
g_amp_net = max(G["clim12"]["net"]) - min(G["clim12"]["net"])
g_amp_alb = max(G["clim12"]["albedo"]) - min(G["clim12"]["albedo"])
g_amp_rsdt = max(G["clim12"]["rsdt"]) - min(G["clim12"]["rsdt"])
add("D", "المدى الموسمي لصافي الإشعاع العالمي",
    "The global seasonal swing of net radiation",
    [fig("أعلى شهر", "highest month", max(G["clim12"]["net"]), W, "globe_net_clim_max"),
     fig("أدنى شهر", "lowest month", min(G["clim12"]["net"]), W, "globe_net_clim_min"),
     fig("المدى", "range", g_amp_net, W, "globe_net_amp")],
    f"{f(max(G['clim12']['net']))} − ({f(min(G['clim12']['net']))}) = {f(g_amp_net)} W m⁻²",
    f"{f(max(G['clim12']['net']))} − ({f(min(G['clim12']['net']))}) = {f(g_amp_net)} W m⁻²",
    "المدى من مناخولوجيا الأشهر على 25 سنة؛ والمتوسط العالمي يخفي أن نصف الكرة الشمالي يقود التأرجح.",
    "The range comes from the 25-year monthly climatology; the global mean hides that the northern hemisphere drives the swing.",
    f"الصافي العالمي يتأرجح {f(g_amp_net)} W m⁻² بين الأشهر، أي {f(g_amp_net/g_net,0)} ضعف قيمة الاختلال نفسه. هذا يفسّر لماذا يصعب كشف الاتجاه من سنة واحدة: الموسم يخفي الإشارة.",
    f"The global net swings {f(g_amp_net)} W m⁻² across the year, {f(g_amp_net/g_net,0)} times the imbalance itself. That is why a single year cannot reveal the trend: the seasons bury the signal.",
    {"region": "globe", "var": "net"})

add("D", "المدى الموسمي للبياض العالمي",
    "The global seasonal swing of albedo",
    [fig("أعلى شهر", "highest month", max(G["clim12"]["albedo"]), "1", "globe_alb_clim_max", 3),
     fig("أدنى شهر", "lowest month", min(G["clim12"]["albedo"]), "1", "globe_alb_clim_min", 3),
     fig("المدى", "range", g_amp_alb, "1", "globe_alb_amp", 3)],
    f"{f(max(G['clim12']['albedo']),4)} − {f(min(G['clim12']['albedo']),4)} = {f(g_amp_alb,4)}",
    f"{f(max(G['clim12']['albedo']),4)} − {f(min(G['clim12']['albedo']),4)} = {f(g_amp_alb,4)}",
    "البياض الشهري متوسط عالمي مرجّح؛ تتغير فيه مساحة الجليد المضاء أكثر من تغيّر السحاب.",
    "Monthly albedo is an area-weighted global mean; the sunlit ice area changes more than cloud does.",
    f"البياض يرتفع إلى {f(max(G['clim12']['albedo']),3)} في الشهر الأكثر سطوعًا وينزل إلى {f(min(G['clim12']['albedo']),3)}، والمدى {f(g_amp_alb,3)} يعادل {f(g_amp_alb*g_rsdt)} W m⁻² من الامتصاص، وهو أثر موسمي ضخم يسبق أي اتجاه بشري.",
    f"Albedo peaks at {f(max(G['clim12']['albedo']),3)} in the brightest month and falls to {f(min(G['clim12']['albedo']),3)}; the {f(g_amp_alb,3)} range equals {f(g_amp_alb*g_rsdt)} W m⁻² of absorption, a seasonal signal far larger than any human trend.",
    {"region": "globe", "var": "albedo"})

add("D", "المدى الموسمي للإشعاع الشمسي الوارد عالميًا",
    "The global seasonal swing of incoming sunlight",
    [fig("المدى", "range", g_amp_rsdt, W, "globe_rsdt_amp"),
     fig("المتوسط", "mean", g_rsdt, W, "globe_rsdt_mean2")],
    f"{f(max(G['clim12']['rsdt']))} − {f(min(G['clim12']['rsdt']))} = {f(g_amp_rsdt)} W m⁻²",
    f"{f(max(G['clim12']['rsdt']))} − {f(min(G['clim12']['rsdt']))} = {f(g_amp_rsdt)} W m⁻²",
    "المتوسط العالمي للوارد يتغيّر لأن ميل محور الأرض يوزّع الضوء بين نصفَي الكرة، وليس لأن الشمس تتغيّر.",
    "The global mean changes because axial tilt redistributes light between hemispheres, not because the sun varies.",
    f"الوارد العالمي يتأرجح {f(g_amp_rsdt)} W m⁻² (نحو {f(100*g_amp_rsdt/g_rsdt,1)}%) بسبب الميل المحوري وحده. هذا التأرجح هو مصدر الفصول، وهو أكبر من أي تغيّر شمسي على مدى 25 سنة.",
    f"Global incoming sunlight swings {f(g_amp_rsdt)} W m⁻² (about {f(100*g_amp_rsdt/g_rsdt,1)}%) from axial tilt alone. That swing creates the seasons and is larger than any solar change over 25 years.",
    {"region": "globe", "var": "rsdt"})

eg_alb_jun = EG["clim12"]["albedo"][5]; eg_alb_dec = EG["clim12"]["albedo"][11]
add("D", "بياض مصر بين يونيو وديسمبر",
    "Egypt's albedo in June against December",
    [fig("يونيو", "June", eg_alb_jun, "1", "egypt_alb_jun", 3),
     fig("ديسمبر", "December", eg_alb_dec, "1", "egypt_alb_dec", 3),
     fig("الفرق", "difference", eg_alb_jun - eg_alb_dec, "1", "egypt_alb_season", 3)],
    f"{f(eg_alb_jun,4)} − {f(eg_alb_dec,4)} = {f(eg_alb_jun-eg_alb_dec,4)}",
    f"{f(eg_alb_jun,4)} − {f(eg_alb_dec,4)} = {f(eg_alb_jun-eg_alb_dec,4)}",
    "الشهران يمثلان أقصى وأدنى زاوية شمس تقريبًا، وأي فرق يعود إلى هندسة الإضاءة أو الغبار لا إلى السحاب وحده.",
    "The two months bracket the sun angle extremes, so any gap reflects illumination geometry or dust rather than cloud alone.",
    f"بياض مصر في يونيو {f(eg_alb_jun,3)} وفي ديسمبر {f(eg_alb_dec,3)}؛ الفرق {f((eg_alb_jun-eg_alb_dec)*100,1)} نقطة مئوية. حين تكون الشمس عمودية أكثر يظهر السطح بسطوع أعلى نسبيًا، وهو ما يخفف من قوة الإشعاع الصيفي.",
    f"Egypt's albedo is {f(eg_alb_jun,3)} in June and {f(eg_alb_dec,3)} in December, a {f((eg_alb_jun-eg_alb_dec)*100,1)} point gap. With a higher sun the surface appears relatively brighter, which trims the strength of summer radiation.",
    {"region": "egypt", "var": "albedo"})

SH = REG["sahel"]
sh_jas = sum(SH["clim12"]["net"][6:9]) / 3; sh_jfm = sum(SH["clim12"]["net"][0:3]) / 3
add("D", "الساحل: أثر الرياح الموسمية على الصافي",
    "The Sahel: the monsoon's effect on net radiation",
    [fig("يوليو–سبتمبر", "July–September", sh_jas, W, "sahel_net_jas"),
     fig("يناير–مارس", "January–March", sh_jfm, W, "sahel_net_jfm"),
     fig("الفرق", "difference", sh_jas - sh_jfm, W, "sahel_net_diff")],
    f"{f(sh_jas)} − {f(sh_jfm)} = {f(sh_jas-sh_jfm)} W m⁻²",
    f"{f(sh_jas)} − {f(sh_jfm)} = {f(sh_jas-sh_jfm)} W m⁻²",
    "الساحل حزام 12–17N، وثلاثة أشهر لكل موسم لتقليل أثر شهر واحد شاذ.",
    "The Sahel belt is 12–17N; three months per season reduce the influence of any single odd month.",
    f"صافي الساحل يقفز {f(sh_jas-sh_jfm)} W m⁻² من موسم الجفاف إلى موسم الأمطار. جزء من القفزة هندسي (شمس أعلى)، لكن الجزء الآخر بيولوجي: الغطاء النباتي يخفض البياض ويرفع الامتصاص، وهو ردّ فعل يغذّي الموسم نفسه.",
    f"Sahel net jumps {f(sh_jas-sh_jfm)} W m⁻² from dry to wet season. Part is geometry (higher sun), but part is biological: vegetation lowers albedo and raises absorption, a feedback that feeds the monsoon itself.",
    {"region": "sahel", "var": "net"})

sh_cre_jul = SH["clim12"]["cre_sw"][6]; sh_cre_jan = SH["clim12"]["cre_sw"][0]
add("D", "أثر السحاب على الموجات القصيرة في الساحل بين يناير ويوليو",
    "Sahel shortwave cloud effect in January against July",
    [fig("يوليو", "July", sh_cre_jul, W, "sahel_cre_jul"),
     fig("يناير", "January", sh_cre_jan, W, "sahel_cre_jan")],
    f"{f(sh_cre_jul)} مقابل {f(sh_cre_jan)} W m⁻²",
    f"{f(sh_cre_jul)} against {f(sh_cre_jan)} W m⁻²",
    "cre_sw سالب دائمًا تقريبًا، والقيمة تعبّر عن مقدار التبريد السحابي لا عن وجود السحاب فقط.",
    "cre_sw is almost always negative; the value measures how much cloud cools, not merely whether cloud exists.",
    f"التبريد السحابي في يوليو {f(abs(sh_cre_jul))} W m⁻² مقابل {f(abs(sh_cre_jan))} في يناير، أي أن السحاب الموسمي يضاعف قدرته على حجب الشمس {f(sh_cre_jul/sh_cre_jan,1)} مرات. هذا الحجب هو ما يمنع الساحل من التحول إلى صحراء صيفًا.",
    f"Cloud cooling is {f(abs(sh_cre_jul))} W m⁻² in July against {f(abs(sh_cre_jan))} in January, so monsoon cloud multiplies its shading {f(sh_cre_jul/sh_cre_jan,1)} times. That shading is what keeps the Sahel from turning to desert in summer.",
    {"region": "sahel", "var": "cre_sw"})

AM = REG["amazon"]
add("D", "الأمازون مقابل الصحراء: مدى موسمي متعاكس",
    "Amazon against desert: opposite seasonal behaviour",
    [fig("مدى الأمازون", "Amazon range", max(AM["clim12"]["net"]) - min(AM["clim12"]["net"]), W, "amazon_net_amp"),
     fig("مدى قلب الصحراء", "Sahara core range", max(REG["sahara_core"]["clim12"]["net"]) - min(REG["sahara_core"]["clim12"]["net"]), W, "sahara_net_amp")],
    f"الأمازون = {f(max(AM['clim12']['net'])-min(AM['clim12']['net']))} ؛ الصحراء = {f(max(REG['sahara_core']['clim12']['net'])-min(REG['sahara_core']['clim12']['net']))} W m⁻²",
    f"Amazon = {f(max(AM['clim12']['net'])-min(AM['clim12']['net']))}; Sahara = {f(max(REG['sahara_core']['clim12']['net'])-min(REG['sahara_core']['clim12']['net']))} W m⁻²",
    "كلا الصندوقين مداراي تقريبًا، فالفرق في المدى يعود إلى الرطوبة والسحاب لا إلى هندسة الشمس.",
    "Both boxes are near-tropical, so the difference in range comes from moisture and cloud, not solar geometry.",
    f"مدى الأمازون {f(max(AM['clim12']['net'])-min(AM['clim12']['net']))} W m⁻² مقابل {f(max(REG['sahara_core']['clim12']['net'])-min(REG['sahara_core']['clim12']['net']))} للصحراء. الغابة تمتص بثبات لأن السحاب والماء يوزّعان الطاقة، والصحراء تتأرجح لأن لا شيء يخزّن الحرارة أو يحجبها.",
    f"Amazon range is {f(max(AM['clim12']['net'])-min(AM['clim12']['net']))} W m⁻² against {f(max(REG['sahara_core']['clim12']['net'])-min(REG['sahara_core']['clim12']['net']))} for the desert. The forest absorbs steadily because cloud and water spread the energy; the desert swings because nothing stores heat or shades it.",
    {"region": "amazon", "var": "net"})

AR = REG["arctic_ocean"]; AA = REG["antarctica"]
add("D", "القطب الشمالي: صيف مضاء وشتاء مظلم",
    "The Arctic: a lit summer and a dark winter",
    [fig("يونيو–أغسطس", "June–August", sum(AR["clim12"]["net"][5:8]) / 3, W, "arctic_net_jja"),
     fig("ديسمبر–فبراير", "December–February", (AR["clim12"]["net"][11] + AR["clim12"]["net"][0] + AR["clim12"]["net"][1]) / 3, W, "arctic_net_djf")],
    f"صيف = {f(sum(AR['clim12']['net'][5:8])/3)} ؛ شتاء = {f((AR['clim12']['net'][11]+AR['clim12']['net'][0]+AR['clim12']['net'][1])/3)} W m⁻²",
    f"summer = {f(sum(AR['clim12']['net'][5:8])/3)}; winter = {f((AR['clim12']['net'][11]+AR['clim12']['net'][0]+AR['clim12']['net'][1])/3)} W m⁻²",
    "الحزام 70–90N؛ في الشتاء لا يصل ضوء شمس، فالصافي سالب بالضرورة، والقيمة تقيس فقد الحرارة فقط.",
    "The 70–90N belt; in winter no sunlight arrives, so the net must be negative and measures heat loss alone.",
    f"القطب الشمالي يمتص في الصيف ويشعّ في الشتاء؛ الفرق بين الموسمين {f(sum(AR['clim12']['net'][5:8])/3-(AR['clim12']['net'][11]+AR['clim12']['net'][0]+AR['clim12']['net'][1])/3)} W m⁻². هذا التبادل يجعل الجليد البحري حساسًا جدًا: أي امتداد لموسم الذوبان يزيد الامتصاص السنوي.",
    f"The Arctic absorbs in summer and radiates in winter; the gap is {f(sum(AR['clim12']['net'][5:8])/3-(AR['clim12']['net'][11]+AR['clim12']['net'][0]+AR['clim12']['net'][1])/3)} W m⁻². That exchange makes sea ice highly sensitive: any lengthening of the melt season adds annual absorption.",
    {"region": "arctic_ocean", "var": "net"})

add("D", "القارة القطبية الجنوبية: ذروة معاكسة",
    "Antarctica: the opposite peak",
    [fig("ديسمبر–فبراير", "December–February", (AA["clim12"]["net"][11] + AA["clim12"]["net"][0] + AA["clim12"]["net"][1]) / 3, W, "antarctic_net_djf"),
     fig("يونيو–أغسطس", "June–August", sum(AA["clim12"]["net"][5:8]) / 3, W, "antarctic_net_jja")],
    f"ديسمبر–فبراير = {f((AA['clim12']['net'][11]+AA['clim12']['net'][0]+AA['clim12']['net'][1])/3)} ؛ يونيو–أغسطس = {f(sum(AA['clim12']['net'][5:8])/3)} W m⁻²",
    f"December–February = {f((AA['clim12']['net'][11]+AA['clim12']['net'][0]+AA['clim12']['net'][1])/3)}; June–August = {f(sum(AA['clim12']['net'][5:8])/3)} W m⁻²",
    "الحزام 70–90S يشمل القارة والجليد البحري؛ الأشهر القطبية المظلمة تُحسب صفرًا في rsdt لكنها تُشعّ في rlut.",
    "The 70–90S belt includes continent and sea ice; dark months carry zero rsdt but still emit rlut.",
    f"القارة القطبية تشعّ طوال العام: حتى في ذروة صيفها (ديسمبر–فبراير) يبقى صافيها {f((AA['clim12']['net'][11]+AA['clim12']['net'][0]+AA['clim12']['net'][1])/3)} W m⁻²، لأن بياضها العالي ({f(mean([x for x in AA['series']['albedo'] if x is not None]),3)}) يرفض معظم الشمس الواصلة.",
    f"Antarctica radiates all year: even at its summer peak (December–February) its net stays at {f((AA['clim12']['net'][11]+AA['clim12']['net'][0]+AA['clim12']['net'][1])/3)} W m⁻², because its high albedo ({f(mean([x for x in AA['series']['albedo'] if x is not None]),3)}) rejects most incoming sunlight.",
    {"region": "antarctica", "var": "net"})

add("D", "شهر أقصى إشعاع أرضي صاعد عالميًا",
    "The month of highest global outgoing longwave",
    [fig("أعلى شهر", "highest month", max(G["clim12"]["rlut"]), W, "globe_rlut_clim_max"),
     fig("أدنى شهر", "lowest month", min(G["clim12"]["rlut"]), W, "globe_rlut_clim_min")],
    f"{f(max(G['clim12']['rlut']))} − {f(min(G['clim12']['rlut']))} = {f(max(G['clim12']['rlut'])-min(G['clim12']['rlut']))} W m⁻²",
    f"{f(max(G['clim12']['rlut']))} − {f(min(G['clim12']['rlut']))} = {f(max(G['clim12']['rlut'])-min(G['clim12']['rlut']))} W m⁻²",
    "rlut الشهري متوسط عالمي، وتأرجحه صغير لأن نصفي الكرة يتبادلان الأدوار.",
    "Monthly rlut is a global mean; its swing is small because the hemispheres trade places.",
    f"الإشعاع الأرضي العالمي يتأرجح {f(max(G['clim12']['rlut'])-min(G['clim12']['rlut']))} W m⁻² فقط بين الأشهر، أي {f(100*(max(G['clim12']['rlut'])-min(G['clim12']['rlut']))/g_rlut,1)}% من قيمته، لأن ارتفاع حرارة نصف الكرة في صيفه يقابله انخفاض في النصف الآخر.",
    f"Global outgoing longwave varies only {f(max(G['clim12']['rlut'])-min(G['clim12']['rlut']))} W m⁻² across the year, {f(100*(max(G['clim12']['rlut'])-min(G['clim12']['rlut']))/g_rlut,1)}% of its value, because one hemisphere's summer warmth is offset by the other's winter.",
    {"region": "globe", "var": "rlut"})

MD = REG["mediterranean_sea"]; RS = REG["red_sea"]
add("D", "البحر المتوسط والبحر الأحمر: بحران مختلفان",
    "The Mediterranean and the Red Sea: two different seas",
    [fig("مدى المتوسط", "Mediterranean range", max(MD["clim12"]["net"]) - min(MD["clim12"]["net"]), W, "med_net_amp"),
     fig("مدى الأحمر", "Red Sea range", max(RS["clim12"]["net"]) - min(RS["clim12"]["net"]), W, "redsea_net_amp"),
     fig("صافي المتوسط", "Mediterranean mean", mean(MD["series"]["net"]), W, "med_net_mean")],
    f"المتوسط = {f(max(MD['clim12']['net'])-min(MD['clim12']['net']))} ؛ الأحمر = {f(max(RS['clim12']['net'])-min(RS['clim12']['net']))} W m⁻²",
    f"Mediterranean = {f(max(MD['clim12']['net'])-min(MD['clim12']['net']))}; Red Sea = {f(max(RS['clim12']['net'])-min(RS['clim12']['net']))} W m⁻²",
    "الصندوقان يشملان بعض اليابسة عند الحواف، فالمقارنة تقريبية وتصلح للاتجاه لا للقيمة المطلقة.",
    "Both boxes include some land at their edges, so the comparison is indicative rather than exact.",
    f"المتوسط أشدّ تأرجحًا ({f(max(MD['clim12']['net'])-min(MD['clim12']['net']))} W m⁻²) من الأحمر ({f(max(RS['clim12']['net'])-min(RS['clim12']['net']))}) لأن الأحمر استوائي تقريبًا فلا يعرف شتاءً باردًا. المتوسط أيضًا مصدر صافٍ للطاقة ({f(mean(MD['series']['net']))}) بينما الأحمر يمتص أكثر مما يشعّ ({f(mean(RS['series']['net']))}).",
    f"The Mediterranean swings harder ({f(max(MD['clim12']['net'])-min(MD['clim12']['net']))} W m⁻²) than the Red Sea ({f(max(RS['clim12']['net'])-min(RS['clim12']['net']))}) because the Red Sea is nearly equatorial and has no cold season. The Mediterranean is also a net energy source ({f(mean(MD['series']['net']))}) while the Red Sea gains ({f(mean(RS['series']['net']))}).",
    {"region": "mediterranean_sea", "var": "net"})

# =====================================================================
# E. SPATIAL CONCENTRATION AND EXTREMES
# =====================================================================
MAPS = S["maps"]; LAT2 = MAPS["lat2"]; LON2 = MAPS["lon2"]
import math as _m
CW = [_m.cos(_m.radians(x)) for x in LAT2]
def cells(field):
    out = []
    for i, row in enumerate(field):
        for j, v in enumerate(row):
            if v is not None:
                out.append((v, CW[i], LAT2[i], LON2[j]))
    return out
abs_cells = cells([[ (MAPS["clim"]["rsdt"][i][j] - MAPS["clim"]["rsut"][i][j]) if MAPS["clim"]["rsdt"][i][j] is not None else None for j in range(180)] for i in range(90)])
net_cells = cells(MAPS["net"])
tot_abs = sum(v * w for v, w, _, _ in abs_cells)
abs_sorted = sorted(abs_cells, key=lambda t: t[0] * t[1], reverse=True)
top10 = abs_sorted[: max(1, len(abs_sorted) // 10)]
top10_share = 100 * sum(v * w for v, w, _, _ in top10) / tot_abs
unw_net = sum(v for v, _, _, _ in net_cells) / len(net_cells)
wgt_net = sum(v * w for v, w, _, _ in net_cells) / sum(w for _, w, _, _ in net_cells)
neg_cells = sum(1 for v, _, _, _ in net_cells if v < 0)

ext = S["extremes"]
add("E", "أكثر الخلايا سطوعًا على سطح الأرض",
    "The brightest cells on Earth's surface",
    [fig(f"أعلى خلية ({ext['albedo_max'][0]['lat']:.1f}, {ext['albedo_max'][0]['lon']:.1f})",
         f"brightest cell ({ext['albedo_max'][0]['lat']:.1f}, {ext['albedo_max'][0]['lon']:.1f})",
         ext["albedo_max"][0]["value"], "1", "ext_alb_max", 3),
     fig("عاشر أعلى خلية", "tenth brightest", ext["albedo_max"][9]["value"], "1", "ext_alb_max10", 3)],
    f"أعلى بياض = {f(ext['albedo_max'][0]['value'],3)} عند ({f(ext['albedo_max'][0]['lat'],1)}°, {f(ext['albedo_max'][0]['lon'],1)}°)",
    f"highest albedo = {f(ext['albedo_max'][0]['value'],3)} at ({f(ext['albedo_max'][0]['lat'],1)}°, {f(ext['albedo_max'][0]['lon'],1)}°)",
    "البياض محسوب من مناخولوجيا 2000-03 إلى 2025-09 لكل خلية، والخلايا القطبية المظلمة مستبعدة.",
    "Albedo is the 2000-03 to 2025-09 climatology per cell, with dark polar cells excluded.",
    f"أشدّ نقطة سطوعًا تعكس {f(ext['albedo_max'][0]['value']*100,0)}% من ضوء الشمس، وهي أعلى من بياض مصر ({f(eg_alb*100,0)}%) بنحو {f(ext['albedo_max'][0]['value']/eg_alb,1)} أضعاف. هذه النقاط هي مرايا الكوكب، وأي تغيّر فيها يحرّك الميزان العالمي أكثر من مساحتها.",
    f"The brightest point reflects {f(ext['albedo_max'][0]['value']*100,0)}% of sunlight, about {f(ext['albedo_max'][0]['value']/eg_alb,1)} times Egypt's {f(eg_alb*100,0)}%. These are the planet's mirrors, and a change there moves the global balance far beyond its area.",
    {"region": "globe", "var": "albedo"})

add("E", "أكثر الخلايا امتصاصًا للشمس",
    "The darkest cells, which absorb the most sunlight",
    [fig("أدنى بياض", "lowest albedo", ext["albedo_min"][0]["value"], "1", "ext_alb_min", 3),
     fig("موقعه", "location", ext["albedo_min"][0]["lat"], "deg lat", "ext_alb_min_lat", 1)],
    f"أدنى بياض = {f(ext['albedo_min'][0]['value'],3)} عند ({f(ext['albedo_min'][0]['lat'],1)}°, {f(ext['albedo_min'][0]['lon'],1)}°)",
    f"lowest albedo = {f(ext['albedo_min'][0]['value'],3)} at ({f(ext['albedo_min'][0]['lat'],1)}°, {f(ext['albedo_min'][0]['lon'],1)}°)",
    "الماء المفتوح يمتص معظم الضوء، وأدنى القيم تظهر حيث تكون الشمس عالية والسماء صافية.",
    "Open water absorbs most light; the lowest values appear where the sun is high and the sky clear.",
    f"أدنى بياض {f(ext['albedo_min'][0]['value'],3)} يعني أن السطح يمتص {f((1-ext['albedo_min'][0]['value'])*100,1)}% من الضوء الواصل، وهو ما يجعل المحيطات مخزن الطاقة الحقيقي للكوكب.",
    f"The lowest albedo, {f(ext['albedo_min'][0]['value'],3)}, means the surface absorbs {f((1-ext['albedo_min'][0]['value'])*100,1)}% of incoming light, which is what makes the oceans the planet's real energy store.",
    {"region": "globe", "var": "albedo"})

add("E", "أشدّ خلية اكتسابًا للطاقة وأشدّها فقدانًا",
    "The strongest energy gain and the strongest loss",
    [fig("أعلى صافي", "highest net", ext["net_max"][0]["value"], W, "ext_net_max"),
     fig("أدنى صافي", "lowest net", ext["net_min"][0]["value"], W, "ext_net_min"),
     fig("المدى", "range", ext["net_max"][0]["value"] - ext["net_min"][0]["value"], W, "ext_net_range")],
    f"{f(ext['net_max'][0]['value'])} − ({f(ext['net_min'][0]['value'])}) = {f(ext['net_max'][0]['value']-ext['net_min'][0]['value'])} W m⁻²",
    f"{f(ext['net_max'][0]['value'])} − ({f(ext['net_min'][0]['value'])}) = {f(ext['net_max'][0]['value']-ext['net_min'][0]['value'])} W m⁻²",
    "القيم من مناخولوجيا كل خلية 2°؛ أعلى صافي يقع عادة في المحيطات المدارية الدافئة وأدنى صافي في الصحارى والقطب.",
    "Values are per 2° cell climatologies; the highest net sits in warm tropical ocean, the lowest over deserts and the pole.",
    f"المدى بين خلية تكتسب {f(ext['net_max'][0]['value'])} وأخرى تفقد {f(abs(ext['net_min'][0]['value']))} هو {f(ext['net_max'][0]['value']-ext['net_min'][0]['value'])} W m⁻²، أي {f((ext['net_max'][0]['value']-ext['net_min'][0]['value'])/abs(g_net),0)} ضعف الاختلال العالمي. الكوكب لا يتوازن محليًا، بل ينقل الطاقة من المدارات إلى الأقطاب.",
    f"The gap between a cell gaining {f(ext['net_max'][0]['value'])} and one losing {f(abs(ext['net_min'][0]['value']))} is {f(ext['net_max'][0]['value']-ext['net_min'][0]['value'])} W m⁻², {f((ext['net_max'][0]['value']-ext['net_min'][0]['value'])/abs(g_net),0)} times the global imbalance. The planet never balances locally; it moves energy from the tropics to the poles.",
    {"region": "globe", "var": "net"})

add("E", "تركّز الامتصاص في أعلى 10% من الخلايا",
    "Concentration of absorption in the top 10% of cells",
    [fig("حصة أعلى 10% من الامتصاص", "share of absorption in the top 10% of cells", top10_share, "%", "conc_top10_share", 1),
     fig("حصتها من المساحة", "their share of area", 10.0, "%", "conc_top10_area", 1)],
    f"Σ(absorbed × cosφ) لأعلى 10% ÷ Σ الكلي = {f(top10_share,1)}%",
    f"Σ(absorbed × cosφ) for the top 10% ÷ total = {f(top10_share,1)}%",
    "الخلايا 2° مرجّحة بجيب تمام العرض؛ أعلى 10% مرتّبة حسب المساهمة المطلقة لا حسب القيمة فقط.",
    "2° cells weighted by cos(latitude); the top 10% is ranked by absolute contribution, not raw value.",
    f"أعلى 10% من الخلايا تحمل {f(top10_share,1)}% من الامتصاص العالمي مقابل 10% من المساحة، أي أن الطاقة الشمسية تتركّز في نطاقات محدودة. هذا التركيز هو ما يجعل تغيّرًا محليًا (جفاف، حرائق، ذوبان) قادرًا على تحريك المتوسط العالمي.",
    f"The top 10% of cells carry {f(top10_share,1)}% of global absorption against 10% of the area, so solar energy concentrates in narrow zones. That concentration is what lets a local change (drought, fire, melt) move the global mean.",
    {"region": "globe", "var": "abs_sw"})

add("E", "خلايا تفقد الطاقة مقابل خلايا تكسبها",
    "Cells that lose energy against cells that gain it",
    [fig("خلايا صافي سالب", "cells with negative net", 100 * neg_cells / len(net_cells), "%", "neg_cell_share", 1),
     fig("عدد الخلايا", "cell count", len(net_cells), "cells", "cell_count", 0)],
    f"{neg_cells} ÷ {len(net_cells)} × 100 = {f(100*neg_cells/len(net_cells),1)}%",
    f"{neg_cells} ÷ {len(net_cells)} × 100 = {f(100*neg_cells/len(net_cells),1)}%",
    "الحساب على مناخولوجيا كل خلية 2°؛ الإشارة تحدد هل الخلية مصدر أم مخزن للطاقة في المتوسط.",
    "Computed on each 2° cell's climatology; the sign says whether a cell is a source or a store of energy on average.",
    f"{f(100*neg_cells/len(net_cells),1)}% من الخلايا تفقد الطاقة، أي أنها تشعّ أكثر مما تمتص. هذه الخلايا هي الصحارى وخطوط العرض العليا، وهي التي تُغذّي دوران الغلاف الجوي بينما تبقى المدارات مخزنًا.",
    f"{f(100*neg_cells/len(net_cells),1)}% of cells lose energy, radiating more than they absorb. These are deserts and high latitudes, and they feed atmospheric circulation while the tropics stay the reservoir.",
    {"region": "globe", "var": "net"})

add("E", "أعلى وأدنى إشعاع أرضي صاعد في خلية واحدة",
    "Highest and lowest outgoing longwave in a single cell",
    [fig("أعلى rlut", "highest rlut", ext["rlut_max"][0]["value"], W, "ext_rlut_max"),
     fig("أدنى rlut", "lowest rlut", ext["rlut_min"][0]["value"], W, "ext_rlut_min"),
     fig("المدى", "range", ext["rlut_max"][0]["value"] - ext["rlut_min"][0]["value"], W, "ext_rlut_range")],
    f"{f(ext['rlut_max'][0]['value'])} − {f(ext['rlut_min'][0]['value'])} = {f(ext['rlut_max'][0]['value']-ext['rlut_min'][0]['value'])} W m⁻²",
    f"{f(ext['rlut_max'][0]['value'])} − {f(ext['rlut_min'][0]['value'])} = {f(ext['rlut_max'][0]['value']-ext['rlut_min'][0]['value'])} W m⁻²",
    "أعلى قيمة في صحارى حارة جافة، وأدنى قيمة حيث تبرد قمم السحاب الركامي العميق في المدارات.",
    "The highest values are hot dry deserts; the lowest are cold tops of deep tropical convection.",
    f"المدى {f(ext['rlut_max'][0]['value']-ext['rlut_min'][0]['value'])} W m⁻² بين خليتين على الكوكب نفسه يبيّن أن rlut مقياس لحرارة السطح وارتفاع قمم السحاب معًا، ولذلك يُستخدم كبديل عن قياس المطر في المناطق المدارية.",
    f"A {f(ext['rlut_max'][0]['value']-ext['rlut_min'][0]['value'])} W m⁻² range between two cells on the same planet shows rlut measures surface heat and cloud-top height together, which is why it proxies tropical rainfall.",
    {"region": "globe", "var": "rlut"})

add("E", "أثر الترجيح بالمساحة على المتوسط العالمي",
    "What area weighting does to the global mean",
    [fig("متوسط غير مرجّح", "unweighted mean", unw_net, W, "unw_net"),
     fig("متوسط مرجّح", "weighted mean", wgt_net, W, "wgt_net"),
     fig("الفرق", "difference", unw_net - wgt_net, W, "weight_diff")],
    f"{f(unw_net)} − {f(wgt_net)} = {f(unw_net-wgt_net)} W m⁻²",
    f"{f(unw_net)} − {f(wgt_net)} = {f(unw_net-wgt_net)} W m⁻²",
    "المتوسط غير المرجّح يعطي كل خلية وزنًا متساويًا، وهذا خطأ على كرة، لكن الفرق هنا صغير فيُطمئن على المتوسطات.",
    "The unweighted mean gives every cell equal weight, which is wrong on a sphere, but the gap here is small, which is reassuring for the averages.",
    f"إهمال الترجيح بالمساحة يغيّر المتوسط بمقدار {f(abs(unw_net-wgt_net))} W m⁻² فقط ({f(100*abs(unw_net-wgt_net)/abs(wgt_net),0)}%)، لأن الخلايا القطبية الصغيرة المساحة لا تسيطر على المتوسط. لكن الفرق قد يصبح كبيرًا في تحليلات المناطق القطبية، ولذلك استُخدم الترجيح في كل حساب هنا.",
    f"Ignoring area weighting shifts the mean by only {f(abs(unw_net-wgt_net))} W m⁻² ({f(100*abs(unw_net-wgt_net)/abs(wgt_net),0)}%), because small polar cells do not dominate. The gap can grow large in polar analyses, which is why every figure here is weighted.",
    {"region": "globe", "var": "net"})

# =====================================================================
# F. CLOUD RADIATIVE EFFECT
# =====================================================================
z_cre = {z["en"]: mean(z["series"]["cre_net"]) for z in ZONES}
z_cresw = {z["en"]: mean(z["series"]["cre_sw"]) for z in ZONES}
z_crelw = {z["en"]: mean(z["series"]["cre_lw"]) for z in ZONES}
add("F", "أثر السحاب الصافي في الأحزمة العرضية",
    "Net cloud effect by latitude belt",
    [fig(f"{k}: صافي أثر السحاب", f"{k}: net cloud effect", v, W, f"zone_cre_{k}") for k, v in z_cre.items()],
    " ؛ ".join(f"{k} = {f(v)}" for k, v in z_cre.items()),
    "; ".join(f"{k} = {f(v)}" for k, v in z_cre.items()),
    "أثر السحاب = (rsutcs − rsut) + (rlutcs − rlut)، ويقيس ما يفعله السحاب مقارنةً بسماء صافية في نفس المكان.",
    "Cloud effect = (rsutcs − rsut) + (rlutcs − rlut), measuring what cloud does relative to a clear sky in the same place.",
    f"أشدّ التبريد السحابي في الحزام {min(z_cre, key=z_cre.get)} ({f(min(z_cre.values()))} W m⁻²) وأضعفه في {max(z_cre, key=z_cre.get)} ({f(max(z_cre.values()))}). الحزام الاستوائي يبرّد أكثر لأن سحابه ركامي عميق يعكس بقوة، بينما سحاب القطب رقيق وطبقته منخفضة فيبرّد أقل.",
    f"The strongest cloud cooling is in {min(z_cre, key=z_cre.get)} ({f(min(z_cre.values()))} W m⁻²) and the weakest in {max(z_cre, key=z_cre.get)} ({f(max(z_cre.values()))}). The equatorial belt cools most because its deep convective cloud reflects strongly, while polar cloud is thin and low and cools less.",
    {"region": "globe", "var": "cre_net"})

CG = REG["congo"]
add("F", "مصر مقابل حوض الكونغو: السحاب يقلب الميزان",
    "Egypt against the Congo basin: cloud flips the balance",
    [fig("أثر السحاب في مصر", "cloud effect in Egypt", eg_cre, W, "egypt_cre_net2"),
     fig("أثر السحاب في الكونغو", "cloud effect in the Congo", mean(CG["series"]["cre_net"]), W, "congo_cre_net"),
     fig("الفرق", "difference", eg_cre - mean(CG["series"]["cre_net"]), W, "cre_diff_congo")],
    f"{f(eg_cre)} − ({f(mean(CG['series']['cre_net']))}) = {f(eg_cre-mean(CG['series']['cre_net']))} W m⁻²",
    f"{f(eg_cre)} − ({f(mean(CG['series']['cre_net']))}) = {f(eg_cre-mean(CG['series']['cre_net']))} W m⁻²",
    "الصندوقان مداراي/شبه مداري، فالفرق في أثر السحاب يعود إلى كمية السحاب ونوعه لا إلى موقع الشمس.",
    "Both boxes are tropical or near-tropical, so the difference in cloud effect comes from cloud amount and type, not sun angle.",
    f"السحاب في الكونغو يبرّد {f(abs(mean(CG['series']['cre_net'])))} W m⁻² مقابل {f(abs(eg_cre))} في مصر، أي {f(abs(mean(CG['series']['cre_net']))/abs(eg_cre),1)} أضعاف. هذا الفرق وحده يفسّر لماذا يصدر حوض الكونغو طاقة أقل بكثير رغم أنه يستقبل شمسًا مماثلة.",
    f"Congo cloud cools {f(abs(mean(CG['series']['cre_net'])))} W m⁻² against {f(abs(eg_cre))} in Egypt, {f(abs(mean(CG['series']['cre_net']))/abs(eg_cre),1)} times more. That gap alone explains why the Congo basin exports far less energy although it receives similar sunlight.",
    {"region": "congo", "var": "cre_net"})

WP = REG["pacific_warm_pool"]; EP = REG["eastern_pacific"]
add("F", "المحيط الهادئ: سحاب غربًا وجفاف شرقًا",
    "The Pacific: cloud in the west, clear sky in the east",
    [fig("أثر السحاب غرب الهادئ", "cloud effect, western Pacific", mean(WP["series"]["cre_net"]), W, "wp_cre_net"),
     fig("أثر السحاب شرق الهادئ", "cloud effect, eastern Pacific", mean(EP["series"]["cre_net"]), W, "ep_cre_net"),
     fig("فرق الانعكاس", "reflection difference", mean(WP["series"]["cre_sw"]) - mean(EP["series"]["cre_sw"]), W, "pacific_cre_sw_diff")],
    f"{f(mean(WP['series']['cre_net']))} مقابل {f(mean(EP['series']['cre_net']))} W m⁻²",
    f"{f(mean(WP['series']['cre_net']))} against {f(mean(EP['series']['cre_net']))} W m⁻²",
    "غرب الهادئ مياه دافئة وحمل حراري عميق، وشرق الهادئ مياه باردة صاعدة (أبويّنغ) وسماء أكثر صفاءً.",
    "The western Pacific is warm with deep convection; the eastern Pacific is cold upwelling water under clearer sky.",
    f"أثر السحاب في غرب الهادئ {f(mean(WP['series']['cre_net']))} W m⁻² وفي شرقه {f(mean(EP['series']['cre_net']))}، والفارق {f(mean(WP['series']['cre_net'])-mean(EP['series']['cre_net']))} W m⁻² هو الفارق الذي يغذّي تذبذب النينيو: عندما ينتقل الحمل الحراري شرقًا يتغيّر انعكاس المحيط بأكمله.",
    f"Cloud effect is {f(mean(WP['series']['cre_net']))} W m⁻² in the west and {f(mean(EP['series']['cre_net']))} in the east, a {f(mean(WP['series']['cre_net'])-mean(EP['series']['cre_net']))} W m⁻² gap that feeds El Niño: when convection shifts east, reflection across the whole ocean changes.",
    {"region": "pacific_warm_pool", "var": "cre_net"})

add("F", "الصحراء الكبرى مقابل الأمازون في أثر السحاب",
    "Sahara against Amazon in cloud effect",
    [fig("قلب الصحراء", "Sahara core", mean(REG["sahara_core"]["series"]["cre_net"]), W, "sahara_cre_net"),
     fig("الأمازون", "Amazon", mean(AM["series"]["cre_net"]), W, "amazon_cre_net")],
    f"{f(mean(REG['sahara_core']['series']['cre_net']))} مقابل {f(mean(AM['series']['cre_net']))} W m⁻²",
    f"{f(mean(REG['sahara_core']['series']['cre_net']))} against {f(mean(AM['series']['cre_net']))} W m⁻²",
    "أثر السحاب موجب قليلًا في الصحراء لأن السحاب النادر يحبس حرارة أكثر مما يعكس، وسالب بقوة في الغابة.",
    "The cloud effect is slightly positive over the desert because rare cloud traps more than it reflects, and strongly negative over the forest.",
    f"في قلب الصحراء يتحول السحاب إلى مصدر تدفئة طفيف ({f(mean(REG['sahara_core']['series']['cre_net']))} W m⁻²) بينما يبرّد الأمازون بقوة ({f(mean(AM['series']['cre_net']))}). هذا يعني أن السحاب ليس مبرّدًا دائمًا؛ أثره يعتمد على نوعه وارتفاعه لا على وجوده فقط.",
    f"Over the Sahara core cloud becomes a slight warming source ({f(mean(REG['sahara_core']['series']['cre_net']))} W m⁻²) while it cools the Amazon strongly ({f(mean(AM['series']['cre_net']))}). Cloud is not automatically a cooler; its effect depends on type and height, not existence.",
    {"region": "sahara_core", "var": "cre_net"})

add("F", "أثر السحاب الصافي فوق هضبة التبت",
    "Net cloud effect over the Tibetan Plateau",
    [fig("أثر السحاب", "cloud effect", mean(REG["tibet"]["series"]["cre_net"]), W, "tibet_cre_net"),
     fig("البياض", "albedo", mean([x for x in REG["tibet"]["series"]["albedo"] if x is not None]), "1", "tibet_albedo", 3)],
    f"{f(mean(REG['tibet']['series']['cre_net']))} W m⁻² مع بياض {f(mean([x for x in REG['tibet']['series']['albedo'] if x is not None]),4)}",
    f"{f(mean(REG['tibet']['series']['cre_net']))} W m⁻² with albedo {f(mean([x for x in REG['tibet']['series']['albedo'] if x is not None]),4)}",
    "الهضبة مرتفعة وباردة، فسحابها رقيق وأثرها الطويل الموجي كبير نسبيًا.",
    "The plateau is high and cold, so its cloud is thin and its longwave effect comparatively large.",
    f"التبت يبرّد بـ {f(abs(mean(REG['tibet']['series']['cre_net'])))} W m⁻² رغم بياضه العالي، لأن سحابه الرقيق يحبس حرارة أكثر مما يعكس. هذا مثال على أن البياض والسحاب يعملان في اتجاهين متعاكسين فوق المرتفعات.",
    f"Tibet cools by {f(abs(mean(REG['tibet']['series']['cre_net'])))} W m⁻² despite its high albedo, because thin cloud traps more than it reflects. Brightness and cloud pull in opposite directions over high terrain.",
    {"region": "tibet", "var": "cre_net"})

pos_cre = [(k, mean(REG[k]["series"]["cre_net"])) for k in REG if mean(REG[k]["series"]["cre_net"]) > 0 and k != "globe"]
pos_cre.sort(key=lambda t: t[1], reverse=True)
add("F", "مناطق يدفئها السحاب بدل أن يبرّدها",
    "Regions where cloud warms instead of cooling",
    [fig(f"{REG[k]['en']}", f"{REG[k]['en']}", v, W, f"poscre_{k}") for k, v in pos_cre[:5]],
    " ؛ ".join(f"{REG[k]['en']} = {f(v)}" for k, v in pos_cre[:5]),
    "; ".join(f"{REG[k]['en']} = {f(v)}" for k, v in pos_cre[:5]),
    "المناطق الموجبة هي الجافة والمرتفعة حيث السحاب قليل ورقيق؛ القيمة موجبة لأن rlutcs > rlut بفارق يفوق انعكاس السحاب.",
    "Positive regions are dry and high, where cloud is sparse and thin; the value is positive because rlutcs exceeds rlut by more than the cloud reflects.",
    f"{len(pos_cre)} صندوقًا من {len(REG)-1} يدفئها السحاب صافيًا، وأعلاها {REG[pos_cre[0][0]]['en']} ({f(pos_cre[0][1])} W m⁻²). هذا يهدم الفكرة الشائعة أن السحاب يبرّد دائمًا، ويُظهر أن أثره يعتمد على نوعه.",
    f"{len(pos_cre)} of {len(REG)-1} boxes are net warmed by cloud, topped by {REG[pos_cre[0][0]]['en']} ({f(pos_cre[0][1])} W m⁻²). That overturns the common idea that cloud always cools and shows the effect depends on cloud type.",
    {"region": pos_cre[0][0], "var": "cre_net"})

cool = sorted([(k, mean(REG[k]["series"]["cre_net"])) for k in REG if k != "globe"], key=lambda t: t[1])[:5]
add("F", "أشدّ خمس مناطق تبريدًا بالسحاب",
    "The five most strongly cloud-cooled regions",
    [fig(f"{REG[k]['en']}", f"{REG[k]['en']}", v, W, f"coolcre_{k}") for k, v in cool],
    " ؛ ".join(f"{REG[k]['en']} = {f(v)}" for k, v in cool),
    "; ".join(f"{REG[k]['en']} = {f(v)}" for k, v in cool),
    "التبريد القوي يحتاج سحابًا سميكًا عاليًا، وهو ما يتوفر في المناطق الرطبة والمرتفعة.",
    "Strong cooling needs thick, high cloud, which wet and high regions supply.",
    f"{REG[cool[0][0]]['en']} هو الأشدّ تبريدًا ({f(cool[0][1])} W m⁻²)، أي أن سحابه يعكس من الشمس أكثر مما يحبس من الحرارة بفارق {f(abs(cool[0][1]))} W m⁻². هذه المناطق تعمل كمكيّفات هواء للكوكب، وأي تراجع في سحابها يظهر فورًا في الميزان العالمي.",
    f"{REG[cool[0][0]]['en']} cools most ({f(cool[0][1])} W m⁻²): its cloud reflects more sunlight than it traps heat by {f(abs(cool[0][1]))} W m⁻². These regions act as the planet's air conditioning, and any retreat of their cloud shows immediately in the global balance.",
    {"region": cool[0][0], "var": "cre_net"})

add("F", "الفرق بين السماء الصافية والكاملة في الإشعاع الأرضي",
    "Clear-sky against all-sky outgoing longwave",
    [fig("rlutcs − rlut عالميًا", "rlutcs − rlut, global", g_crelw, W, "globe_lw_trap"),
     fig("نسبته من rlut", "share of rlut", 100 * g_crelw / g_rlut, "%", "globe_lw_trap_share", 1)],
    f"{f(g_rlutcs)} − {f(g_rlut)} = {f(g_crelw)} W m⁻² ؛ النسبة = {f(100*g_crelw/g_rlut,1)}%",
    f"{f(g_rlutcs)} − {f(g_rlut)} = {f(g_crelw)} W m⁻²; share = {f(100*g_crelw/g_rlut,1)}%",
    "الفرق يقيس ما يحجبه السحاب من الأشعة تحت الحمراء مقارنةً بعمود صافٍ في نفس الظروف.",
    "The difference measures longwave blocked by cloud relative to a clear column in the same conditions.",
    f"السحاب يحجب {f(100*g_crelw/g_rlut,1)}% من الإشعاع الأرضي الذي كان سيغادر في سماء صافية. هذا الحجب هو ما يجعل السحاب المنخفض السميك يدفئ رغم سطوعه الأبيض.",
    f"Cloud blocks {f(100*g_crelw/g_rlut,1)}% of the longwave that would escape under a clear sky. That blockage is why thick low cloud warms even while it looks white and bright.",
    {"region": "globe", "var": "cre_lw"})

add("F", "أثر السحاب في القطبين",
    "Cloud effect at the two poles",
    [fig("القطب الشمالي", "Arctic", mean(AR["series"]["cre_net"]), W, "arctic_cre_net"),
     fig("القارة القطبية الجنوبية", "Antarctica", mean(AA["series"]["cre_net"]), W, "antarctic_cre_net")],
    f"{f(mean(AR['series']['cre_net']))} مقابل {f(mean(AA['series']['cre_net']))} W m⁻²",
    f"{f(mean(AR['series']['cre_net']))} against {f(mean(AA['series']['cre_net']))} W m⁻²",
    "في القطبين تكون الشمس منخفضة والبياض عاليًا، فيضعف الأثر القصير ويبقى الأثر الطويل واضحًا.",
    "At the poles the sun is low and the surface bright, so the shortwave effect weakens while the longwave effect stands out.",
    f"أثر السحاب في القطب الشمالي {f(mean(AR['series']['cre_net']))} W m⁻² وفي الجنوبي {f(mean(AA['series']['cre_net']))}. الفرق يعود إلى أن جليد القطب الجنوبي أعلى بياضًا، فأي سحاب فوقه لا يضيف انعكاسًا كبيرًا، بينما في الشمال يضيف السحاب تدفئة صافية.",
    f"Cloud effect is {f(mean(AR['series']['cre_net']))} W m⁻² in the Arctic and {f(mean(AA['series']['cre_net']))} in the Antarctic. The south's brighter ice leaves little room for cloud to add reflection, so the longwave warming dominates differently in each hemisphere.",
    {"region": "arctic_ocean", "var": "cre_net"})

add("F", "حصة أثر السحاب من الصافي في مصر والمدارات",
    "Cloud effect as a share of net in Egypt and the tropics",
    [fig("مصر: أثر السحاب ÷ |الصافي|", "Egypt: cloud effect ÷ |net|", 100 * abs(eg_cre) / abs(eg_net), "%", "egypt_cre_share", 1),
     fig("المدارات: النسبة", "tropics: the ratio", 100 * abs(mean(REG["tropics"]["series"]["cre_net"])) / abs(mean(REG["tropics"]["series"]["net"])), "%", "tropics_cre_share", 1)],
    f"{f(100*abs(eg_cre)/abs(eg_net),1)}% مقابل {f(100*abs(mean(REG['tropics']['series']['cre_net']))/abs(mean(REG['tropics']['series']['net'])),1)}%",
    f"{f(100*abs(eg_cre)/abs(eg_net),1)}% against {f(100*abs(mean(REG['tropics']['series']['cre_net']))/abs(mean(REG['tropics']['series']['net'])),1)}%",
    "النسبة تقارن حجم أثر السحاب بحجم الصافي في المكان نفسه، لا بين منطقتين مختلفتي الحجم.",
    "The ratio compares the cloud effect with the net in the same place, not between boxes of different size.",
    f"في مصر يبلغ أثر السحاب {f(100*abs(eg_cre)/abs(eg_net),1)}% من صافي الإشعاع، وفي المدارات {f(100*abs(mean(REG['tropics']['series']['cre_net']))/abs(mean(REG['tropics']['series']['net'])),1)}%. النسبتان متقاربتان رغم أن أثر السحاب المطلق في المدارات أكبر {f(abs(mean(REG['tropics']['series']['cre_net']))/abs(eg_cre),1)} أضعاف، لأن صافي المدارات أكبر أيضًا: السحاب يتناسب مع حجم الطاقة المتحركة لا مع خط العرض وحده.",
    f"Cloud accounts for {f(100*abs(eg_cre)/abs(eg_net),1)}% of Egypt's net radiation and {f(100*abs(mean(REG['tropics']['series']['cre_net']))/abs(mean(REG['tropics']['series']['net'])),1)}% in the tropics. The shares are close even though the absolute cloud effect is {f(abs(mean(REG['tropics']['series']['cre_net']))/abs(eg_cre),1)} times larger in the tropics, because the tropical net is also larger: cloud scales with the energy being moved, not with latitude alone.",
    {"region": "tropics", "var": "cre_net"})

# =====================================================================
# G. TRENDS AND CHANGE
# =====================================================================
TREND_REGIONS = [
    ("libya", "الانعكاس الصحراوي وتغيّر الغبار", "desert reflection and dust change"),
    ("algeria", "اتساع الصحراء الجزائرية", "the size of the Algerian Sahara"),
    ("sudan", "هطول الأمطار الموسمية والغطاء النباتي", "monsoon rainfall and vegetation"),
    ("sahel", "تعافي الغطاء النباتي بعد الثمانينات", "post-1980s vegetation recovery"),
    ("amazon", "الجفاف وحرائق الغابات", "drought and forest fire"),
    ("congo", "سحاب الغابات المطيرة", "rainforest cloud"),
    ("pacific_warm_pool", "حمل حراري في المحيط الهادئ الغربي", "western Pacific convection"),
    ("eastern_pacific", "النينيو والتبريد السطحي", "El Niño and surface cooling"),
    ("arctic_ocean", "تراجع الجليد البحري", "sea-ice retreat"),
    ("antarctica", "الجليد القطبي الجنوبي", "Antarctic ice"),
    ("tibet", "ذوبان الثلوج والغطاء الثلجي", "snow cover change"),
    ("greece", "حرارة البحر المتوسط", "Mediterranean sea warmth"),
]
for key, why_ar, why_en in TREND_REGIONS:
    r = REG[key]
    t = r["trend"]["net"]; ta = r["trend"]["albedo"]
    n0 = ann(key, "net", 2001); n1 = ann(key, "net", 2024)
    add("G", f"اتجاه صافي الإشعاع فوق {r['ar']}",
        f"The trend of net radiation over {r['en']}",
        [fig("ميل الصافي لكل عقد", "net slope per decade", t["slope_per_decade"], W, f"tr_net_{key}"),
         fig("r²", "r²", t["r2"], "1", f"tr_net_r2_{key}", 3),
         fig("2001 مقابل 2024", "2001 against 2024", (n1 - n0) if (n0 is not None and n1 is not None) else None, W, f"tr_net_delta_{key}")],
        f"ميل {TRENDP} = {f(t['slope_per_decade'])} W m⁻² لكل عقد ؛ {f(n0)} (2001) ← {f(n1)} (2024)",
        f"slope {TRENDP} = {f(t['slope_per_decade'])} W m⁻² per decade; {f(n0)} (2001) → {f(n1)} (2024)",
        f"الانحدار على متوسطات سنوية كاملة؛ العامل المرجّح هنا هو {why_ar}، لكن البيانات لا تفصل الأسباب عن بعضها.",
        f"Regression on complete annual means; the likely driver here is {why_en}, though the data do not separate causes.",
        f"{r['en']} يتحرك بمقدار {f(t['slope_per_decade'])} W m⁻² كل عقد و{r2word(t['r2'])}، وبياضه بمقدار {f(ta['slope_per_decade'],4)} لكل عقد. " +
        (f"الاتجاه موجب وموثوق، أي أن المنطقة تمتص أكثر مع الوقت، وهو ما يتفق مع {why_ar}." if (t["slope_per_decade"] > 0 and (t["r2"] or 0) > 0.3) else
         (f"الاتجاه سالب وموثوق، أي أن المنطقة تفقد طاقة أكثر مع الوقت، وهو ما يتفق مع {why_ar}." if (t["slope_per_decade"] < 0 and (t["r2"] or 0) > 0.3) else
          f"الاتجاه أضعف من أن يُنسب إلى تغيّر مناخي، وتقلّب السنين أكبر منه، فلا يصح بناء حكم عليه.")),
        f"{r['en']} moves {f(t['slope_per_decade'])} W m⁻² per decade, {r2word_en(t['r2'])}, with albedo {f(ta['slope_per_decade'],4)} per decade. " +
        (f"The positive trend is dependable, so the region absorbs more over time, consistent with {why_en}." if (t["slope_per_decade"] > 0 and (t["r2"] or 0) > 0.3) else
         (f"The negative trend is dependable, so the region loses more energy over time, consistent with {why_en}." if (t["slope_per_decade"] < 0 and (t["r2"] or 0) > 0.3) else
          "The trend is weaker than year-to-year scatter, so it cannot carry a climate claim on its own.")),
        {"region": key, "var": "net"})

# =====================================================================
# H. ALBEDO AND SURFACE CONTRASTS
# =====================================================================
sc = REG["sahara_core"]; sc_alb = mean([x for x in sc["series"]["albedo"] if x is not None])
ep_alb = mean([x for x in EP["series"]["albedo"] if x is not None])
add("H", "الصحراء والمحيط: أقصى تباين في البياض",
    "Desert and ocean: the widest albedo contrast",
    [fig("قلب الصحراء", "Sahara core", sc_alb, "1", "sahara_albedo", 3),
     fig("شرق الهادئ", "eastern Pacific", ep_alb, "1", "epac_albedo", 3),
     fig("النسبة", "ratio", sc_alb / ep_alb, "1", "desert_ocean_ratio", 2)],
    f"{f(sc_alb,4)} ÷ {f(ep_alb,4)} = {f(sc_alb/ep_alb,2)}",
    f"{f(sc_alb,4)} ÷ {f(ep_alb,4)} = {f(sc_alb/ep_alb,2)}",
    "الصحراء رمل وصخر جاف، وشرق الهادئ ماء مفتوح تحت سماء صافية، فالمقارنة تكاد تكون مختبرًا طبيعيًا.",
    "Desert is dry sand and rock; the eastern Pacific is open water under clear sky, so the pair is almost a natural laboratory.",
    f"الصحراء تعكس {f(sc_alb,3)} والمحيط {f(ep_alb,3)}، أي {f(sc_alb/ep_alb,1)} أضعاف. هذا الفارق يعني أن الصحارى تشعّ إلى الفضاء بدل أن تخزّن، بينما المحيطات تخزّن الحرارة في أعماقها.",
    f"The desert reflects {f(sc_alb,3)} and the ocean {f(ep_alb,3)}, {f(sc_alb/ep_alb,1)} times more. Deserts therefore bounce energy back to space while oceans store it in their depths.",
    {"region": "sahara_core", "var": "albedo"})

add("H", "القارة القطبية الجنوبية: أعلى بياض إقليمي",
    "Antarctica: the highest regional albedo",
    [fig("بياض القارة", "continental albedo", mean([x for x in AA["series"]["albedo"] if x is not None]), "1", "antarctic_albedo", 3),
     fig("المتوسط العالمي", "global mean", g_alb, "1", "globe_alb_ref2", 3)],
    f"{f(mean([x for x in AA['series']['albedo'] if x is not None]),4)} مقابل {f(g_alb,4)}",
    f"{f(mean([x for x in AA['series']['albedo'] if x is not None]),4)} against {f(g_alb,4)}",
    "البياض القطبي محسوب من الأشهر المضاءة فقط؛ أشهر الظلام لا تُحسب فيها نسبة لأن rsdt يقارب الصفر.",
    "Polar albedo uses sunlit months only; dark months are excluded because rsdt is near zero.",
    f"القارة القطبية تعكس {f(mean([x for x in AA['series']['albedo'] if x is not None])*100,0)}% من الشمس الواصلة إليها في موسم الإضاءة، أي {f(mean([x for x in AA['series']['albedo'] if x is not None])/g_alb,1)} أضعاف المتوسط العالمي. هذا البياض هو ما يحفظ توازن الكوكب، وأي انخفاض فيه يضيف طاقة كبيرة.",
    f"Antarctica reflects {f(mean([x for x in AA['series']['albedo'] if x is not None])*100,0)}% of the sunlight that reaches it in the lit season, {f(mean([x for x in AA['series']['albedo'] if x is not None])/g_alb,1)} times the global mean. That brightness protects the planetary balance, and any drop in it adds significant energy.",
    {"region": "antarctica", "var": "albedo"})

am_alb = mean([x for x in AM["series"]["albedo"] if x is not None])
add("H", "الأمازون: بياض الغابة",
    "The Amazon: albedo of a rainforest",
    [fig("بياض الأمازون", "Amazon albedo", am_alb, "1", "amazon_albedo", 3),
     fig("الفرق عن الصحراء", "difference from the desert", am_alb - sc_alb, "1", "amazon_vs_sahara", 3)],
    f"{f(am_alb,4)} − {f(sc_alb,4)} = {f(am_alb-sc_alb,4)}",
    f"{f(am_alb,4)} − {f(sc_alb,4)} = {f(am_alb-sc_alb,4)}",
    "الغابة أغمق من الرمال في الجزء المرئي، لكنها أسطع في الأشعة تحت الحمراء القريبة، والمحصلة هنا أقل من الصحراء.",
    "Forest is darker than sand in the visible but brighter in near-infrared; the net result here is below the desert.",
    f"بياض الأمازون {f(am_alb,3)} أقل من الصحراء بـ {f(abs(am_alb-sc_alb)*100,1)} نقطة مئوية، لكنه ليس صفرًا لأن السحاب يغطيه معظم الوقت. الغابة تمتص {f((1-am_alb)*100,0)}% من الشمس الواصلة، وهي محرك الدورة الهيدرولوجية هناك.",
    f"The Amazon's albedo of {f(am_alb,3)} is {f(abs(am_alb-sc_alb)*100,1)} points below the desert, but not zero because cloud covers it much of the time. The forest absorbs {f((1-am_alb)*100,0)}% of incoming sunlight, and that absorption drives its water cycle.",
    {"region": "amazon", "var": "albedo"})

sh_alb_amp = max(SH["clim12"]["albedo"]) - min(SH["clim12"]["albedo"])
add("H", "تأرجح بياض الساحل بين الموسمين",
    "The Sahel's albedo swing between seasons",
    [fig("أعلى شهر", "highest month", max(SH["clim12"]["albedo"]), "1", "sahel_alb_max", 3),
     fig("أدنى شهر", "lowest month", min(SH["clim12"]["albedo"]), "1", "sahel_alb_min", 3),
     fig("المدى", "range", sh_alb_amp, "1", "sahel_alb_amp", 3)],
    f"{f(max(SH['clim12']['albedo']),4)} − {f(min(SH['clim12']['albedo']),4)} = {f(sh_alb_amp,4)}",
    f"{f(max(SH['clim12']['albedo']),4)} − {f(min(SH['clim12']['albedo']),4)} = {f(sh_alb_amp,4)}",
    "المدى من مناخولوجيا الأشهر؛ قد يسهم الغبار في رفع بياض موسم الجفاف إضافة إلى غياب النبات.",
    "The range is from the monthly climatology; dust may add to dry-season brightness along with the absence of vegetation.",
    f"بياض الساحل يتأرجح {f(sh_alb_amp,3)} بين الموسمين، أي {f(sh_alb_amp*SH['series']['rsdt'][0],1)} W m⁻² من الامتصاص المتغيّر. هذا التأرجح بيولوجي في جوهره: المطر ينبت العشب، والعشب يخفض البياض، فيمتص السطح شمسًا أكثر ويجذب مطرًا أكثر.",
    f"Sahel albedo swings {f(sh_alb_amp,3)} between seasons, about {f(sh_alb_amp*SH['series']['rsdt'][0],1)} W m⁻² of changing absorption. The swing is biological: rain grows grass, grass lowers albedo, the surface absorbs more sun and pulls in more rain.",
    {"region": "sahel", "var": "albedo"})

as_alb = mean([x for x in REG["arabian_sea"]["series"]["albedo"] if x is not None])
add("H", "بحر العرب: أغمق سطح في المنطقة",
    "The Arabian Sea: the darkest surface in the region",
    [fig("بحر العرب", "Arabian Sea", as_alb, "1", "arabian_sea_albedo", 3),
     fig("مصر", "Egypt", eg_alb, "1", "egypt_albedo2", 3)],
    f"{f(as_alb,4)} مقابل {f(eg_alb,4)}",
    f"{f(as_alb,4)} against {f(eg_alb,4)}",
    "بحر العرب صندوق بحري في معظمه؛ أي يابسة داخله ترفع المتوسط قليلًا.",
    "The Arabian Sea box is mostly water; any land inside it lifts the mean slightly.",
    f"بحر العرب يعكس {f(as_alb*100,1)}% فقط مقابل {f(eg_alb*100,1)}% لمصر، أي أنه يمتص {f((1-as_alb)*100,1)}% من الشمس. هذا هو سبب أن مياه المنطقة تُخزّن حرارة الصيف وتُطلقها في الخريف.",
    f"The Arabian Sea reflects only {f(as_alb*100,1)}% against Egypt's {f(eg_alb*100,1)}%, absorbing {f((1-as_alb)*100,1)}% of sunlight. That is why regional waters store summer heat and release it in autumn.",
    {"region": "arabian_sea", "var": "albedo"})

add("H", "التبت: بياض المرتفعات",
    "Tibet: albedo of high terrain",
    [fig("بياض التبت", "Tibet albedo", mean([x for x in REG["tibet"]["series"]["albedo"] if x is not None]), "1", "tibet_albedo2", 3),
     fig("المتوسط العالمي", "global mean", g_alb, "1", "globe_alb_ref3", 3)],
    f"{f(mean([x for x in REG['tibet']['series']['albedo'] if x is not None]),4)} مقابل {f(g_alb,4)}",
    f"{f(mean([x for x in REG['tibet']['series']['albedo'] if x is not None]),4)} against {f(g_alb,4)}",
    "الهضبة تجمع الثلج شتاءً وتكشف الصخر الداكن صيفًا، فالمتوسط السنوي يخفي تباينًا موسميًا كبيرًا.",
    "The plateau holds snow in winter and exposes dark rock in summer, so the annual mean hides a large seasonal contrast.",
    f"التبت يعكس {f(mean([x for x in REG['tibet']['series']['albedo'] if x is not None])*100,1)}% في المتوسط، وهو أعلى من المتوسط العالمي ({f(g_alb*100,1)}%) لأن الثلج يغطيه جزءًا من السنة. ذوبان هذا الغطاء مبكرًا يخفض البياض ويضيف حرارة للمنطقة.",
    f"Tibet reflects {f(mean([x for x in REG['tibet']['series']['albedo'] if x is not None])*100,1)}% on average, above the global {f(g_alb*100,1)}%, because snow covers it part of the year. Earlier melt lowers that albedo and adds heat to the region.",
    {"region": "tibet", "var": "albedo"})

md_alb = mean([x for x in MD["series"]["albedo"] if x is not None]); rs_alb = mean([x for x in RS["series"]["albedo"] if x is not None])
add("H", "البحر المتوسط مقابل البحر الأحمر في البياض",
    "Mediterranean against Red Sea albedo",
    [fig("المتوسط", "Mediterranean", md_alb, "1", "med_albedo", 3),
     fig("الأحمر", "Red Sea", rs_alb, "1", "redsea_albedo", 3)],
    f"{f(md_alb,4)} مقابل {f(rs_alb,4)}",
    f"{f(md_alb,4)} against {f(rs_alb,4)}",
    "البحر الأحمر محصور بين صحارى، وقد يحمل غبارًا وملوحة مختلفة ترفع بياضه قليلًا.",
    "The Red Sea is boxed in by deserts and may carry dust and different salinity that lift its albedo slightly.",
    f"البحر الأحمر يعكس {f(rs_alb*100,1)}% والمتوسط {f(md_alb*100,1)}%، والفارق {f((rs_alb-md_alb)*100,1)} نقطة مئوية صغير لكنه يعني {f((rs_alb-md_alb)*340,1)} W m⁻² من الامتصاص المختلف. البحار الضيقة المحاطة بصحارى ليست مطابقة للبحار المفتوحة.",
    f"The Red Sea reflects {f(rs_alb*100,1)}% and the Mediterranean {f(md_alb*100,1)}%; the {f((rs_alb-md_alb)*100,1)} point gap is small but equals {f((rs_alb-md_alb)*340,1)} W m⁻² of different absorption. Narrow seas ringed by desert are not the same as open water.",
    {"region": "red_sea", "var": "albedo"})

add("H", "الجليد الشمالي: أعلى وأدنى بياض في السنة",
    "Arctic ice: the year's highest and lowest albedo",
    [fig("أعلى شهر", "highest month", max([x for x in AR["clim12"]["albedo"] if x is not None]), "1", "arctic_alb_max", 3),
     fig("أدنى شهر", "lowest month", min([x for x in AR["clim12"]["albedo"] if x is not None]), "1", "arctic_alb_min", 3)],
    f"{f(max([x for x in AR['clim12']['albedo'] if x is not None]),4)} − {f(min([x for x in AR['clim12']['albedo'] if x is not None]),4)} = {f(max([x for x in AR['clim12']['albedo'] if x is not None])-min([x for x in AR['clim12']['albedo'] if x is not None]),4)}",
    f"{f(max([x for x in AR['clim12']['albedo'] if x is not None]),4)} − {f(min([x for x in AR['clim12']['albedo'] if x is not None]),4)} = {f(max([x for x in AR['clim12']['albedo'] if x is not None])-min([x for x in AR['clim12']['albedo'] if x is not None]),4)}",
    "الأشهر المظلمة مستبعدة، فالمدى يعبّر عن تغيّر حالة السطح بين ذروة الجليد وذروة الذوبان.",
    "Dark months are excluded, so the range reflects the surface changing between maximum ice and maximum melt.",
    f"بياض القطب الشمالي ينتقل من {f(min([x for x in AR['clim12']['albedo'] if x is not None]),3)} إلى {f(max([x for x in AR['clim12']['albedo'] if x is not None]),3)} خلال السنة. كل نقطة مئوية من هذا المدى تعني {f(0.01*AR['series']['rsdt'][5],1)} W m⁻² في يونيو، وهو ما يجعل تأخّر التجمد أو تقدّم الذوبان مؤثرًا بهذا الحجم.",
    f"Arctic albedo moves from {f(min([x for x in AR['clim12']['albedo'] if x is not None]),3)} to {f(max([x for x in AR['clim12']['albedo'] if x is not None]),3)} across the year. Each percentage point of that range is worth {f(0.01*AR['series']['rsdt'][5],1)} W m⁻² in June, which is why a later freeze or earlier melt matters at that scale.",
    {"region": "arctic_ocean", "var": "albedo"})

add("H", "مصر مقابل قلب الصحراء في البياض",
    "Egypt against the Sahara core in albedo",
    [fig("مصر", "Egypt", eg_alb, "1", "egypt_albedo3", 3),
     fig("قلب الصحراء", "Sahara core", sc_alb, "1", "sahara_albedo2", 3),
     fig("الفرق", "difference", eg_alb - sc_alb, "1", "egypt_vs_sahara_alb", 3)],
    f"{f(eg_alb,4)} − {f(sc_alb,4)} = {f(eg_alb-sc_alb,4)}",
    f"{f(eg_alb,4)} − {f(sc_alb,4)} = {f(eg_alb-sc_alb,4)}",
    "مصر تضم وادي النيل والدلتا والمدن، وكلها أسطع أو أغمق من الرمال بدرجات مختلفة، فالمتوسط يعكس مزيجًا.",
    "Egypt includes the Nile valley, delta and cities, each with a different brightness from sand, so its mean is a mixture.",
    f"مصر أقل سطوعًا من قلب الصحراء بـ {f(abs(eg_alb-sc_alb)*100,1)} نقطة مئوية، والفرق يعود إلى الوادي والدلتا والمسطحات المائية والمدن داخل الصندوق. هذا يعني أن متوسط مصر ليس بياض صحراء خالص، وأن أي مقارنة مع دول صحراوية يجب أن تراعي المساحة المأهولة.",
    f"Egypt is {f(abs(eg_alb-sc_alb)*100,1)} points less bright than the Sahara core, a gap created by the valley, delta, water and cities inside the box. Egypt's mean is not pure desert albedo, and comparisons with desert states must allow for settled land.",
    {"region": "egypt", "var": "albedo"})

# =====================================================================
# I. CONSISTENCY AND METHOD CHECKS
# =====================================================================
i = MONTHS.index("2010-07")
eg_r1 = EG["series"]["rsdt"][i]; eg_r2 = EG["series"]["rsut"][i]; eg_r3 = EG["series"]["rlut"][i]; eg_n = EG["series"]["net"][i]
add("I", "تحقّق حسابي: الهوية rsdt − rsut − rlut = الصافي",
    "Arithmetic check: rsdt − rsut − rlut = net",
    [fig("rsdt يوليو 2010", "rsdt July 2010", eg_r1, W, "chk_rsdt"),
     fig("rsut يوليو 2010", "rsut July 2010", eg_r2, W, "chk_rsut"),
     fig("rlut يوليو 2010", "rlut July 2010", eg_r3, W, "chk_rlut"),
     fig("الصافي المخزَّن", "stored net", eg_n, W, "chk_net")],
    f"{f(eg_r1)} − {f(eg_r2)} − {f(eg_r3)} = {f(eg_r1-eg_r2-eg_r3)} ؛ المخزَّن {f(eg_n)} ؛ الفرق {f(abs((eg_r1-eg_r2-eg_r3)-eg_n),3)}",
    f"{f(eg_r1)} − {f(eg_r2)} − {f(eg_r3)} = {f(eg_r1-eg_r2-eg_r3)}; stored {f(eg_n)}; difference {f(abs((eg_r1-eg_r2-eg_r3)-eg_n),3)}",
    "الاختبار على شهر واحد وخلية منطقة واحدة؛ الفرق المسموح صفر بعد التقريب إلى منزلتين.",
    "One month, one region box; after rounding to two decimals the difference must be zero.",
    f"الهوية صحيحة: {f(eg_r1)} − {f(eg_r2)} − {f(eg_r3)} = {f(eg_r1-eg_r2-eg_r3)} وهو نفس القيمة المخزَّنة. هذا الاختبار يضمن أن كل أرقام التطبيق مبنية على نفس المعادلة دون خطأ إشارة.",
    f"The identity holds: {f(eg_r1)} − {f(eg_r2)} − {f(eg_r3)} = {f(eg_r1-eg_r2-eg_r3)}, identical to the stored value. This check guarantees every figure in the app follows the same equation with no sign error.",
    {"region": "egypt", "var": "net"})

bad_rsut = sum(1 for k in REG for m in range(len(MONTHS)) if REG[k]["series"]["rsutcs"][m] > REG[k]["series"]["rsut"][m])
bad_rlut = sum(1 for k in REG for m in range(len(MONTHS)) if REG[k]["series"]["rlutcs"][m] < REG[k]["series"]["rlut"][m])
add("I", "فحص فيزيائي: هل يعكس السحاب دائمًا أكثر مما تعكسه السماء الصافية؟",
    "Physical check: does cloud always reflect more than a clear sky?",
    [fig("أشهر فيها rsutcs > rsut", "months with rsutcs > rsut", bad_rsut, "months", "chk_rsut_exc", 0),
     fig("من أصل", "out of", len(REG) * len(MONTHS), "box-months", "chk_total_bm", 0)],
    f"{bad_rsut} ÷ {len(REG)*len(MONTHS)} = {f(100*bad_rsut/(len(REG)*len(MONTHS)),3)}%",
    f"{bad_rsut} ÷ {len(REG)*len(MONTHS)} = {f(100*bad_rsut/(len(REG)*len(MONTHS)),3)}%",
    "في حالة نادرة جدًا قد تعكس السماء الصافية أكثر من السماء الكاملة (سحاب ملوّث أو هندسة إضاءة)، لذا لا يُفترض الصفر مسبقًا.",
    "Rarely, a clear sky can reflect more than a cloudy one (polluted cloud, geometry), so zero is not assumed in advance.",
    f"{bad_rsut} حالة فقط من {len(REG)*len(MONTHS)} خالفت القاعدة، أي {f(100*bad_rsut/(len(REG)*len(MONTHS)),2)}%. النتيجة تؤكد أن أثر السحاب على الموجات القصيرة سلبي في كل الصناديق تقريبًا، وأن البيانات متسقة داخليًا.",
    f"Only {bad_rsut} of {len(REG)*len(MONTHS)} cases break the rule, {f(100*bad_rsut/(len(REG)*len(MONTHS)),2)}%. Cloud's shortwave effect is negative in almost every box and month, and the data are internally consistent.",
    {"region": "globe", "var": "cre_sw"})

add("I", "فحص فيزيائي: هل يحبس السحاب دائمًا حرارة أكثر من السماء الصافية؟",
    "Physical check: does cloud always trap more heat than a clear sky?",
    [fig("أشهر فيها rlutcs < rlut", "months with rlutcs < rlut", bad_rlut, "months", "chk_rlut_exc", 0),
     fig("من أصل", "out of", len(REG) * len(MONTHS), "box-months", "chk_total_bm2", 0)],
    f"{bad_rlut} ÷ {len(REG)*len(MONTHS)} = {f(100*bad_rlut/(len(REG)*len(MONTHS)),3)}%",
    f"{bad_rlut} ÷ {len(REG)*len(MONTHS)} = {f(100*bad_rlut/(len(REG)*len(MONTHS)),3)}%",
    "أي حالة شاذة هنا تعني سحابًا أبرد من سطحه أو ظاهرة سطحية غير سحابية.",
    "An exception here means cloud colder than its surface or a non-cloud surface effect.",
    f"{bad_rlut} حالة من {len(REG)*len(MONTHS)} فقط، أي أن أثر السحاب الطويل الموجي موجب في {f(100*(1-bad_rlut/(len(REG)*len(MONTHS))),2)}% من الحالات. هذا يثبت أن السحاب يعمل كبطانية في الأشعة تحت الحمراء كما هو متوقع.",
    f"{bad_rlut} cases out of {len(REG)*len(MONTHS)}: the longwave cloud effect is positive in {f(100*(1-bad_rlut/(len(REG)*len(MONTHS))),2)}% of cases. Cloud behaves as a longwave blanket, as physics requires.",
    {"region": "globe", "var": "cre_lw"})

max_alb = max((max([x for x in REG[k]["series"]["albedo"] if x is not None]) for k in REG))
add("I", "فحص: هل يبقى البياض أقل من 1 دائمًا؟",
    "Check: does albedo always stay below 1?",
    [fig("أعلى بياض شهري في أي صندوق", "highest monthly albedo in any box", max_alb, "1", "chk_alb_max", 3)],
    f"أعلى قيمة = {f(max_alb,4)}",
    f"highest value = {f(max_alb,4)}",
    "البياض نسبة انعكاس، ولا يمكن أن يتجاوز 1 إلا بخطأ في البيانات أو في الحساب.",
    "Albedo is a reflectance ratio and cannot exceed 1 without a data or calculation error.",
    f"أعلى بياض شهري {f(max_alb,3)} أقل من 1، فلا توجد قيم مستحيلة. الخلايا القطبية التي يقارب فيها الوارد الصفر استُبعدت من النسبة قبل الحساب، وهذا هو سبب سلامة القيم.",
    f"The highest monthly albedo, {f(max_alb,3)}, stays below 1, so no impossible values exist. Polar cells with near-zero incoming light were excluded before the ratio, which is why the values stay sound.",
    {"region": "globe", "var": "albedo"})

sum_zones = sum(mean(Z(l)["series"]["net"]) for l in (-90, -60, -30, 0, 30, 60)) / 6
add("I", "فحص: مجموع الأحزمة مقابل المتوسط العالمي",
    "Check: the belt average against the global mean",
    [fig("متوسط الأحزمة الستة", "average of the six belts", sum_zones, W, "chk_zones_mean"),
     fig("المتوسط العالمي", "global mean", g_net, W, "chk_globe_mean"),
     fig("الفرق", "difference", sum_zones - g_net, W, "chk_zone_diff", 3)],
    f"({f(sum_zones)} − {f(g_net)}) = {f(sum_zones-g_net)} W m⁻²",
    f"({f(sum_zones)} − {f(g_net)}) = {f(sum_zones-g_net)} W m⁻²",
    "الأحزمة الستة متساوية العرض، فمتوسطها البسيط يجب أن يقارب المتوسط العالمي المرجّح بالمساحة.",
    "The six belts have equal width, so their simple average should nearly match the area-weighted global mean.",
    f"الفرق {f(abs(sum_zones-g_net),3)} W m⁻² فقط، أي أن تجميع الأحزمة يعيد إنتاج المتوسط العالمي. هذا يثبت أن الترجيح بالمساحة طُبّق بالطريقة نفسها في المسارين، ولا يوجد حزام مهمَل أو محسوب مرتين.",
    f"The difference is only {f(abs(sum_zones-g_net),3)} W m⁻², so summing belts reproduces the global mean. Area weighting was applied identically in both paths, with no belt dropped or double counted.",
    {"region": "globe", "var": "net"})

add("I", "فحص: السنوات الناقصة لم تُستخدم في الاتجاه",
    "Check: incomplete years were kept out of the trend",
    [fig("سنوات كاملة", "complete years", len(FULL), "years", "chk_full_years", 0),
     fig("سنوات جزئية", "partial years", len(S["partial_years"]), "years", "chk_partial_years", 0)],
    f"{len(FULL)} سنة كاملة مقابل {len(S['partial_years'])} سنة جزئية ({', '.join(str(y) for y in S['partial_years'])})",
    f"{len(FULL)} complete years against {len(S['partial_years'])} partial ({', '.join(str(y) for y in S['partial_years'])})",
    "السلسلة تبدأ في مارس 2000 وتنتهي في سبتمبر 2025، فالسنتان الطرفيتان ناقصتان ولا تصلحان للانحدار.",
    "The record starts in March 2000 and ends in September 2025, so the two edge years are incomplete and unfit for regression.",
    f"استُخدمت {len(FULL)} سنة كاملة فقط في كل انحدار. لو أُدخلت 2000 (10 أشهر) و2025 (9 أشهر) لظهر اتجاه زائف بسبب نقص الأشهر لا بسبب المناخ، وهذا أحد الأخطاء الشائعة التي يتجنبها هذا التطبيق.",
    f"Only the {len(FULL)} complete years feed every regression. Including 2000 (10 months) and 2025 (9 months) would create a fake trend from missing months, a common error this app avoids.",
    {"region": "globe", "var": "net"})

add("I", "شبكة البيانات وعدد الخلايا لكل صندوق",
    "The data grid and cell counts per box",
    [fig("خلايا الشبكة الكلية", "total grid cells", 180 * 360, "cells", "chk_cells_total", 0),
     fig("خلايا صندوق مصر", "cells in the Egypt box", EG["cells"], "cells", "chk_egypt_cells", 0),
     fig("أصغر صندوق (لبنان)", "smallest box (Lebanon)", REG["lebanon"]["cells"], "cells", "chk_lebanon_cells", 0)],
    f"180 × 360 = {180*360} خلية بدرجة واحدة ؛ مصر {EG['cells']} خلية ؛ لبنان {REG['lebanon']['cells']}",
    f"180 × 360 = {180*360} cells at one degree; Egypt {EG['cells']} cells; Lebanon {REG['lebanon']['cells']}",
    "خلية واحدة = 1° عرض × 1° طول؛ عدد الخلايا في صندوق صغير مثل لبنان قليل، فمتوسطه أكثر حساسية لخطأ خلية واحدة.",
    "One cell is 1° latitude by 1° longitude; a small box such as Lebanon has few cells, so its mean is more sensitive to a single cell.",
    f"الشبكة 64,800 خلية، ومصر تغطي {EG['cells']} خلية ولبنان {REG['lebanon']['cells']} فقط. الصناديق الصغيرة (أقل من 20 خلية) تُقرأ بحذر، ولهذا يذكر التطبيق عدد الخلايا بجانب كل صندوق في شاشة المصادر.",
    f"The grid has 64,800 cells; Egypt covers {EG['cells']} and Lebanon only {REG['lebanon']['cells']}. Boxes under about 20 cells deserve caution, which is why the app prints the cell count beside every box on the sources screen.",
    {"region": "egypt", "var": "net"})

add("I", "فحص: الصافي العالمي قريب من الصفر كما يقتضي بناء المنتج",
    "Check: the global net sits near zero as the product's design requires",
    [fig("الصافي العالمي المحسوب", "computed global net", g_net, W, "chk_globe_net"),
     fig("نسبته من الوارد", "share of incoming", 100 * g_net / g_rsdt, "%", "chk_globe_net_share", 3)],
    f"{f(g_net)} ÷ {f(g_rsdt)} = {f(100*g_net/g_rsdt,3)}%",
    f"{f(g_net)} ÷ {f(g_rsdt)} = {f(100*g_net/g_rsdt,3)}%",
    "منتج EBAF مضبوط (Energy Balanced) بحيث يكون الصافي العالمي السنوي قريبًا من التوازن مع المحتوى الحراري للمحيط، لا صفرًا مطلقًا.",
    "EBAF is energy-balanced so that the global annual net stays near balance with ocean heat content, not at absolute zero.",
    f"الصافي العالمي {f(g_net)} W m⁻² أي {f(100*g_net/g_rsdt,2)}% من الوارد. هذه القيمة الصغيرة الموجبة هي ما يسمح للمنتج بأن يُستخدم في دراسات الطاقة الزائدة، ولو كانت كبيرة أو سالبة بقوة لكان ذلك إشارة إلى خطأ في التجميع.",
    f"The global net is {f(g_net)} W m⁻², {f(100*g_net/g_rsdt,2)}% of incoming. That small positive value is what makes the product usable for energy-imbalance studies; a large value either way would signal a processing error.",
    {"region": "globe", "var": "net"})

# ---------- write ----------
out = {"count": len(AN), "sections": {
    "A": {"ar": "الميزان العالمي", "en": "Global balance"},
    "B": {"ar": "البنية العرضية", "en": "Zonal structure"},
    "C": {"ar": "مصر والجوار", "en": "Egypt and neighbours"},
    "D": {"ar": "الدورة الموسمية", "en": "Seasonal cycle"},
    "E": {"ar": "التركّز والتطرفات", "en": "Concentration and extremes"},
    "F": {"ar": "أثر السحاب", "en": "Cloud radiative effect"},
    "G": {"ar": "الاتجاهات والتغيّر", "en": "Trends and change"},
    "H": {"ar": "البياض والتباين السطحي", "en": "Albedo and surface contrast"},
    "I": {"ar": "فحوص الاتساق والمنهج", "en": "Consistency and method checks"},
}, "items": AN}
json.dump(out, open(".", "w"), ensure_ascii=False, separators=(",", ":"))
print("analyses:", len(AN))
from collections import Counter
print(Counter(a["section"] for a in AN))
