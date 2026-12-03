"""Produce the Persian HW6 report in the university laboratory report format.

Run solve_hw6.py first; report values and plots are read from its outputs.
The .tex is editable and may be compiled with XeLaTeX and xepersian.
The PDF uses the same cover, XB Niloofar fonts, contents, figures and values as
the editable XeLaTeX source. ReportLab provides a reproducible PDF fallback on
systems without a functioning TeX installation.
"""

from __future__ import annotations

import argparse
import io
import json
import re
from pathlib import Path

import arabic_reshaper
from bidi.algorithm import get_display
from matplotlib.mathtext import math_to_image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parent.parent  # experiment folder (contains data/, code/, report/)
REPORT = ROOT / "report"
RESULTS = REPORT / "results"
OUT_TEX = REPORT / "Report_HW6.tex"
OUT_PDF = REPORT / "Report_HW6.pdf"
FONT_DIR = REPORT / "fonts"
LOGO = REPORT / "assets" / "sharif_logo_clean.png"
PERSIAN_NAMES = {"random": "تصادفی", "central": "مرکزی", "temporal": "تمپورال", "deep": "عمقی"}
TITLE = "گزارش آزمایش ششم: مکان‌یابی منابع مغزی"
COURSE = "آزمایشگاه پردازش سیگنال و تصاویر پزشکی"
BLUE = colors.HexColor("#19364F")
INK = colors.black
SHORT_TITLE = "آزمایش ششم: مکان‌یابی منابع مغزی"
UNIVERSITY = "دانشگاه صنعتی شریف"
AUTHOR_FA = "رضا کاظمینی مقدم و محمد رضا مهدوی"
AUTHOR_EN = "Reza Kazemini Moghaddam and Mohammad Reza Mahdavi"
STUDENTS = (("رضا کاظمینی مقدم", "401102361"), ("محمد رضا مهدوی", "401102637"))
INSTRUCTOR = "مرضیه برکات"
TERM = "پاییز ۱۴۰۵"


def f(x, digits=3):
    """Format a measured number; avoid a misleading printed negative zero."""
    if abs(float(x)) < 0.5 * 10 ** (-digits):
        x = 0.0
    return f"{float(x):.{digits}f}"


def vec(x, digits=3):
    return "(" + ", ".join(f(v, digits) for v in x) + ")"


def xyz(x):
    return vec(x, 1)


def latin(x):
    """Mark inline Latin text/numerals for reliable bidirectional layout."""
    return "[[" + str(x) + "]]"


def pct(x):
    return f(100 * x, 3) + "%"


def sci(x):
    return f"{float(x):.2e}"


def heading(s, level=1):
    return ("heading", s, level)


def para(s):
    return ("para", s)


def note(s):
    return ("note", s)


def equation(s):
    return ("equation", s)


def figure(name, caption, height):
    return ("figure", name, caption, height)


def table(headers, rows, widths, row_height=23, font_size=9.6):
    assert len(headers) == len(widths) and abs(sum(widths) - 1) < 0.001
    assert all(len(row) == len(headers) for row in rows)
    return ("table", headers, rows, widths, row_height, font_size)


def content(data):
    """All prose, equations, tables and figures have one authoritative source."""
    c = {r["case"]: r for r in data["cases"]}
    r = c["random"]
    n = data["N_sources"]
    row = data["source_row_1based"]
    alpha = data["mne_lambda"]
    peaks = r["peak_samples_1based"]
    k = len(peaks)
    sbar = r["mean_source"]
    pages = []

    pages.append([
        ("hero", TITLE, "مدل کروی سه‌لایه، حل مستقیم و معکوس EEG"),
        para("هدف آزمایش، ساخت مدل پیشرو از منابع دوقطبی مغز تا الکترودهای سطح سر، شبیه‌سازی فعالیت اسپایکی و بازسازی مکان و جهت منبع از پتانسیل الکترودهاست. همه محاسبات با پایتون و داده‌ها و توابع ارائه‌شده در دستور کار انجام شده‌اند."),
        heading("۱. داده‌های ورودی و مدل سر", 2),
        table(["محتوا", "فایل"], [
            ["نام و مختصات نرمال‌شده 21 الکترود", "ElecPosXYZ.mat"],
            ["28 مثلث برای نمایش سطح سر", "ElecPatch.mat"],
            [f"ماتریس فعالیت اسپایکی {latin('20 × 10240')}", "Interictal.mat"],
            ["محاسبه ماتریس بهره؛ پارامترها و نمایش سطح", "ForwardModel_3shell.m / Main.m / Display_Potential_3D.m"],
        ], [.44, .56], 29, 9.0),
        para("شعاع لایه‌های مغز، جمجمه و پوست به‌ترتیب از داخل به خارج 8، 8.5 و 9.2 سانتی‌متر است. ضرایب رسانایی و ضرایب مدل به‌صورت زیر، عیناً از فایل اصلی فراخوانی شده‌اند."),
        table(["Mu", "Lambda", "Sigma", "R (cm)", "لایه"], [
            [f(data["Mu"][i], 4), f(data["Lambda"][i], 4), f"{data['Sigma'][i]:.3g}", f(data["R_cm"][i],1), lab]
            for i, lab in enumerate(["مغز", "جمجمه", "پوست سر"])
        ], [.17, .18, .19, .18, .28], 23, 10),
        para("مختصات واقعی الکترودها برای رسم برابر 9.2 برابر بردارهای نرمال‌شده است. در محاسبه ماتریس بهره، تابع MATLAB از شعاع داخلی 8 برای مختصات مؤثر الکترود استفاده می‌کند؛ برای یکسان ماندن مدل عددی، همین قرارداد حفظ شده است."),
        note("واحد مکان سانتی‌متر است. چون نرخ نمونه‌برداری و کالیبراسیون دامنه در MAT مشخص نشده‌اند، محور زمان با شماره نمونه (از 1) و دامنه با واحد دلخواه (a.u.) بیان شده است."),
        heading("خلاصه نتیجه", 2),
        para(f"تعداد نقاط کاندید {latin(n)}، ابعاد ماتریس بهره {latin(str(data['GainMat_shape'][0]) + ' × ' + str(data['GainMat_shape'][1]))} و تعداد اسپایک‌های آشکارشده در سطر انتخابی {latin(k)} است. روش MNE برای منبع مرکزی بهترین نتیجه را داد؛ مدل تک‌دوقطبی در شبیه‌سازی بدون نویز هر چهار منبع را بازیابی کرد."),
    ])

    pages.append([
        heading("۲. بخش‌های الف، ب و پ | مدل پیشرو و هندسه"),
        para("رزولوشن شبکه 1 سانتی‌متر انتخاب شد. تابع پایتون با همان ترتیب حافظه و شرط تابع داده‌شده، ابتدا شبکه زیر را ساخته و سپس نقاط خارج از کره داخلی را حذف می‌کند:"),
        equation(r"x,y\in\{-8,-7,\ldots,8\},\quad z\in\{-0.8,0.2,\ldots,7.2\},\quad x^2+y^2+z^2<8^2"),
        para(f"توجه: شروع محور z از {latin('-0.8')} و شرط اکید کوچک‌تر از شعاع، مطابق کد MATLAB است. در نتیجه یک صفحه اندکی پایین‌تر از استوا نیز در شبکه مدل وجود دارد. تعداد کل نقاط {latin(n)} است. انتخاب تصادفی بخش پ از نقاط دارای z نامنفی صورت گرفت."),
        heading("معادلات محاسبه بهره", 2),
        para("برای هر لایه s، مکان مؤثر منبع با بردار «رو» و موقعیت مؤثر الکترود با بردار e مشخص می‌شوند. تعاریف و جمع وزن‌دار ماتریس پیشرو مطابق تابع اصلی‌اند:"),
        equation(r"\rho=\mathrm{Mu}_s r_i,\quad \delta=e-\rho,\quad d=\|\delta\|,\quad b=\|e\|"),
        equation(r"C_1=\frac{2\delta\cdot\rho}{d^3}+\frac{1}{d}-\frac{1}{b},\quad C_2=\frac{2}{d^3}+\frac{d+b}{bd(bd+b^2-\rho\cdot e)}"),
        equation(r"h_s=\frac{(C_1-C_2\rho\cdot e)\rho+C_2\|\rho\|^2e}{4\pi\sigma_3\|\rho\|^2},\quad G_i(e,:)=\sum_{s=1}^{3}\mathrm{Lambda}_s h_s^T"),
        para(f"مکان‌ها در {latin('LocMat (3 × '+str(n)+')')} و بهره در {latin('GainMat (21 × '+str(3*n)+')')} ذخیره شده‌اند. ستون‌های هر سه مؤلفه x، y و z از یک منبع پشت‌سر هم‌اند. رتبه ماتریس {latin(data['GainMat_rank'])} و اختلاف بیشینه آزمون اسکالر و برداری {latin(sci(data['forward_validation_max_abs_error']))} بود."),
        heading("منبع تصادفی با جهت شعاعی", 2),
        para(f"با بذر {latin(data['seed'])}، نقطه شماره {latin(r['true_index_1based'])} (شماره‌گذاری از 1) با مکان واقعی {latin(xyz(r['true_xyz_cm']))} سانتی‌متر انتخاب شد. جهت واحد شعاعی آن {latin(vec(r['true_direction'],4))} است؛ یعنی بردار مکان بر طول آن تقسیم شده است."),
        figure("01_grid_electrodes.png", "شکل ۱. تمام نقاط کاندید، 21 الکترود و دوقطبی تصادفی (ستاره و فلش قرمز). سمت راست نمای بالای سر است.", 218),
    ])

    pages.append([
        heading("۳. بخش ت | تولید پتانسیل زمانی الکترودها"),
        para(f"سطر شماره {latin(row)} از ماتریس {latin('Interictal.mat')} به دلیل دارا بودن چهار اسپایک مثبت واضح، به‌عنوان فعالیت زمانی منبع انتخاب شد. این سطر {latin(data['source_samples'])} نمونه دارد و برای همه سناریوها یکسان استفاده شده است."),
        equation(r"q_i(t)=u\,s(t),\qquad V(t)=G_iq_i(t)=(G_i u)s(t)"),
        para("در این رابطه u جهت واحد دوقطبی، s فعالیت اسپایکی و G_i زیرماتریس بهره 21 در 3 مربوط به مکان منبع است. ضرب ماتریسی برای همه نمونه‌ها در یک مرحله انجام شد و ماتریس EEG با ابعاد 21 در 10240 به دست آمد."),
        note("همه سیگنال‌های شکل با یک مقیاس دامنه و افست عمودی ثابت نمایش داده شده‌اند؛ بنابراین تفاوت دامنه و قطبیت بین الکترودها حفظ شده است. کانال نشان‌دار با ستاره مرجع انتخاب قله‌های مثبت است."),
        figure("eeg_random.png", "شکل ۲. پتانسیل هر 21 الکترود برحسب شماره نمونه؛ خط‌های قرمز عمودی زمان‌های مشترک اسپایک را نشان می‌دهند.", 360),
        para(f"در منبع تصادفی، الکترود {latin(r['reference_electrode'])} بیشترین بهره مثبت و پتانسیل میانگین {latin(f(max(r['mean_potentials']),4))} دارد. معکوس بودن شکل موج در الکترودهایی با بهره منفی نتیجه وزن فضایی مدل است، نه رخداد اسپایک جدید."),
        para("تمام نمونه‌های سیگنال منبع، ماتریس EEG و بهره جهت‌دار هر الکترود در فایل‌های case_random.mat و case_random.npz ذخیره شده‌اند."),
    ])

    peak_rows = [[f(data["source_mean_per_window"][i],4), f(r["reference_peak_values"][i],4),
                  f"{r['window_samples_1based'][i][0]} - {r['window_samples_1based'][i][-1]}", str(p), str(i+1)]
                 for i, p in enumerate(peaks)]
    pages.append([
        heading("۴. بخش ث | استخراج قله‌های مثبت و میانگین‌گیری"),
        para(f"برای حفظ توپوگرافی علامت‌دار، الکترود دارای بزرگ‌ترین بهره مثبت به‌عنوان مرجع انتخاب شد (در حالت تصادفی {latin(r['reference_electrode'])}). قله‌ها روی همین کانال با find_peaks و آستانه مقاوم زیر استخراج شدند؛ هر کانال مثبت نیز همان زمان‌ها را داشت."),
        equation(r"b=\mathrm{median}(v),\quad \sigma_r=1.4826\,\mathrm{median}(|v-b|),\quad v[p]\geq b+5\sigma_r"),
        para(f"برجستگی قله حداقل پنج برابر انحراف معیار مقاوم و فاصله حداقل 7 نمونه تعیین شد. میانه و انحراف معیار مقاوم کانال مرجع به‌ترتیب {latin(f(r['reference_baseline'],5))} و {latin(f(r['reference_robust_sigma'],5))} محاسبه شدند. برای هر قله p پنجره متقارن p-3 تا p+3 (هفت نمونه شامل مرکز) انتخاب شد."),
        table(["میانگین منبع", "قله مرجع (a.u.)", "بازه 7 نمونه", "نمونه قله", "ردیف"], peak_rows,
              [.22, .22, .24, .20, .12], 24, 10),
        figure("02_spike_windows.png", "شکل ۳. پنجره‌های هفت نمونه‌ای حول چهار قله مثبت؛ نمونه مرکزی با نقطه قرمز مشخص است.", 160),
        heading("بردار اندازه‌گیری برای حل معکوس", 2),
        equation(r"m_e=\frac{1}{7K}\sum_{k=1}^{K}\sum_{\tau=-3}^{3}V_e[p_k+\tau],\qquad K=" + str(k)),
        para(f"برای هر الکترود، 28 مقدار (چهار پنجره هفت نمونه‌ای) با علامت اصلی میانگین گرفته شد؛ در نتیجه بردار m با 21 مؤلفه و میانگین دامنه منبع {latin(f(sbar,6))} به دست آمد. از یک زمان مشترک برای همه الکترودها استفاده شد تا علامت پتانسیل الکترودهای منفی نیز حفظ شود."),
        note("قله‌ها و مرز پنجره‌ها برای هر چهار حالت در spike_peaks.csv و نمونه‌های پنجره‌ها در فایل‌های عددی هر حالت ذخیره شده‌اند."),
    ])

    mean_rows = [[f(c[key]["mean_potentials"][i],3) for key in ("deep", "temporal", "central", "random")] + [name]
                 for i,name in enumerate(data["electrode_names"])]
    pages.append([
        heading("۵. بخش ث | نگاشت رنگی و پتانسیل میانگین"),
        para("سطح سر با همان 28 وجه مثلثی ElecPatch ساخته شد. روی هر مثلث، مقادیر رأس‌ها درون‌یابی خطی شده‌اند؛ نقشه نمای بالا معادل نمایش تابع Display_Potential_3D.m و رنگ قرمز/آبی متناظر پتانسیل مثبت/منفی است."),
        figure("03_random_scalp_3d.png", "شکل ۴. سطح سه‌بعدی و نمای بالای نقشه پتانسیل میانگین برای حالت تصادفی؛ نوار رنگی در واحد دلخواه است.", 185),
        heading("جدول پتانسیل میانگین هر 21 الکترود (a.u.)", 2),
        table(["عمقی", "تمپورال", "مرکزی", "تصادفی", "الکترود"], mean_rows, [.20,.20,.20,.20,.20], 16.3, 9.2),
        para("این جدول بردار m را در هر چهار حالت نشان می‌دهد. مقادیر کامل و مختصات واقعی الکترودها در electrode_means.csv ذخیره شده‌اند."),
    ])

    pages.append([
        heading("۶. بخش‌های ج، چ و ح | حل معکوس با MNE"),
        para(f"مسئله وارون دارای 21 اندازه‌گیری و {latin(3*n)} مجهول گشتاور است و جواب یکتا ندارد. روش برآورد کمینه‌هنجار بدون وزن‌دهی عمق، با جریمه درجه دوم، جواب توزیعی زیر را به دست می‌دهد:"),
        equation(r"\hat q=\mathrm{arg\,min}_q\left(\|m-Gq\|_2^2+\alpha\|q\|_2^2\right)"),
        equation(r"\hat q=G^T(GG^T+\alpha I_{21})^{-1}m,\qquad \alpha=10^{-3}\frac{\mathrm{tr}(GG^T)}{21}"),
        para(f"در هر چهار حالت پارامتر ثابت {latin(f(alpha,7))} استفاده شد. برای جلوگیری از وارون‌گیری صریح، دستگاه 21 در 21 با numpy.linalg.solve حل شد. سپس دامنه و جهت هر دوقطبی از سه مؤلفه گشتاور آن به دست آمد:"),
        equation(r"a_i=\|\hat q_i\|_2,\quad \hat i=\mathrm{arg\,max}_i\,a_i,\quad \hat u=\hat q_{\hat i}/a_{\hat i}"),
        equation(r"e_r=\|r_{\hat i}-r_i\|_2,\qquad e_\theta=\cos^{-1}(u^T\hat u)\times180/\pi"),
        table(["جهت واحد (ux, uy, uz)", "مکان (cm)", "اندیس", "حالت"], [
            [vec(r["true_direction"],4), xyz(r["true_xyz_cm"]), str(r["true_index_1based"]), "واقعی"],
            [vec(r["mne_direction"],4), xyz(r["mne_xyz_cm"]), str(r["mne_index_1based"]), "MNE"],
        ], [.40, .30, .13, .17], 26, 9.5),
        para(f"در حالت تصادفی، دامنه بیشینه تخمین {latin(f(r['mne_peak_amplitude'],6))}، خطای مکان {latin(f(r['mne_location_error_cm'],3))} سانتی‌متر و خطای جهت {latin(f(r['mne_angle_error_deg'],3))} درجه است. نُرم نسبی باقیمانده {latin(pct(r['mne_relative_residual']))} است."),
        figure("maps_random.png", "شکل ۵. نقشه پتانسیل، دامنه نسبی MNE و مکان واقعی و تخمین‌زده‌شده؛ فلش‌ها جهت دوقطبی را نشان می‌دهند.", 215),
        note("نزدیک بودن پتانسیل بازسازی‌شده به m لزوماً به معنای مکان‌یابی صحیح نیست؛ جواب کمینه‌هنجار می‌تواند فعالیت را بین منابع متعدد توزیع کند."),
    ])

    explanatory = {
        "central": "جهت شعاعی و مکان نزدیک تاج سر موجب پتانسیل مثبت متمرکز در Cz شده است. توزیع دامنه MNE نیز در همان نقطه به بیشینه می‌رسد و مکان درست است.",
        "temporal": "جهت مماسی با شعاع دوقطبی عمود است. دو لوب مثبت و منفی در جلو و عقب سر ایجاد شده‌اند؛ با وجود نزدیکی به کورتکس، MNE بیشینه را در مکان متفاوتی قرار می‌دهد.",
        "deep": "منبع در فاصله حدود 6.15 سانتی‌متر از سطح داخلی قرار دارد. پتانسیل روی الکترودهای بیشتری پخش می‌شود و MNE بدون وزن‌دهی عمق، بیشینه را به سمت نقاط سطحی‌تر انتقال می‌دهد.",
    }
    for label, key in [("۷", "central"), ("۸", "temporal"), ("۹", "deep")]:
        d = c[key]
        direction = {"central": "شعاعی", "temporal": "مماسی", "deep": "مایل"}[key]
        title = {"central": "کورتکس مرکزی", "temporal": "کورتکس تمپورال", "deep": "منبع عمقی"}[key]
        pages.append([
            heading(f"{label}. بخش خ | {title}"),
            para(f"مکان واقعی {latin(xyz(d['true_xyz_cm']))} سانتی‌متر (اندیس {latin(d['true_index_1based'])})، فاصله از سطح داخلی {latin(f(d['depth_from_inner_surface_cm'],3))} سانتی‌متر، جهت {direction} {latin(vec(d['true_direction'],4))} است. کانال مرجع {latin(d['reference_electrode'])}، قله‌ها همان چهار نمونه و میانگین منبع {latin(f(d['mean_source'],6))} است."),
            table(["خطای جهت (deg)", "خطای مکان (cm)", "جهت تخمین MNE", "مکان تخمین (cm)"], [[
                f(d["mne_angle_error_deg"],3), f(d["mne_location_error_cm"],3), vec(d["mne_direction"],4), xyz(d["mne_xyz_cm"])
            ]], [.20,.20,.34,.26], 25, 9.0),
            figure(f"eeg_{key}.png", f"شکل { {'central':'۶','temporal':'۸','deep':'۱۰'}[key] }. سیگنال زمانی تمام 21 الکترود و قله‌های مشترک.", 275),
            figure(f"maps_{key}.png", f"شکل { {'central':'۷','temporal':'۹','deep':'۱۱'}[key] }. نقشه پتانسیل و توزیع دامنه جواب MNE برای {title}.", 202),
            para(explanatory[key]),
        ])

    pages.append([
        heading("۱۰. بخش خ | مقایسه نتایج مکان‌یابی"),
        para("جهت و مکان دوقطبی برای سه سناریوی خواسته‌شده تغییر داده شد. همه شرایط دیگر (فعالیت زمانی، پنجره‌ها، تعداد الکترودها و پارامتر MNE) یکسان ماندند تا مقایسه عادلانه باشد."),
        table(["خطای جهت (deg)", "خطای مکان (cm)", "مکان تخمین MNE", "مکان واقعی", "حالت"], [
            [f(d["mne_angle_error_deg"],3), f(d["mne_location_error_cm"],3), xyz(d["mne_xyz_cm"]),
             xyz(d["true_xyz_cm"]), PERSIAN_NAMES[d["case"]]] for d in data["cases"]
        ], [.17,.17,.25,.26,.15], 25, 9.1),
        heading("دامنه بیشینه جواب و کیفیت بازسازی پتانسیل", 2),
        table(["خطای نسبی پتانسیل (%)", "دامنه بیشینه MNE", "اندیس تخمین", "حالت"], [
            [f(100*d["mne_relative_residual"],4), f(d["mne_peak_amplitude"],6),
             str(d["mne_index_1based"]), PERSIAN_NAMES[d["case"]]] for d in data["cases"]
        ], [.28,.27,.24,.21], 24, 9.7),
        figure("04_method_comparison.png", "شکل ۱۲. مقایسه خطای مکانی و زاویه‌ای MNE و مدل تک‌دوقطبی (الگوریتم بخش امتیازی).", 180),
        para("بهترین عملکرد MNE مربوط به منبع مرکزی شعاعی است. در حالت تمپورال، تغییر جهت به مماسی موجب اختلاف زاویه‌ای بزرگ شد. در حالت عمقی نیز میدان پخش‌تر و اثر کمینه‌هنجار باعث خطای مکانی قابل‌توجه شده است. در هر چهار حالت باقیمانده پتانسیل کوچک است، اما تخمین مکان الزاماً دقیق نیست."),
        note("نتایج مربوط به شبیه‌سازی کنترل‌شده با شبکه 1 سانتی‌متری و مدل پیشرو داده‌شده است. نمی‌توان اختلاف‌ها را فقط به عمق نسبت داد، زیرا جهت نیز در سناریوها تغییر کرده است."),
    ])

    bonus_rows = []
    for d in data["cases"]:
        bonus_rows.append([sci(d["sa_sse"]), f(d["sa_angle_error_deg"],6), f(d["sa_location_error_cm"],3),
                           str(d["sa_index_1based"]), PERSIAN_NAMES[d["case"]]])
    pages.append([
        heading("۱۱. بخش د (امتیازی) | مدل پارامتری تک‌دوقطبی"),
        para("با فرض وجود یک منبع، مجهول مکان شماره نقطه i و سه مؤلفه گشتاور q هستند. تابع هزینه تعیین‌شده در دستور کار برای هر مکان با کمترین مربعات و سپس با جستجوی مکان کمینه شد:"),
        equation(r"J(i,q)=\|m-G_iq\|_2^2,\qquad q_i^*=G_i^+m,\qquad J_i=\|m-G_iq_i^*\|_2^2"),
        para(f"در جستجوی تبرید شبیه‌سازی‌شده (Simulated Annealing)، هر پیشنهاد یک همسایه شبکه یا (با احتمال 0.35) نقطه تصادفی سراسری است. دما از 0.2 تا 10 به توان منفی 9، به صورت هندسی کاهش یافت. برای هر حالت {latin(data['sa_restarts'])} شروع مستقل و {latin(data['sa_steps_per_restart'])} گام در هر شروع انجام شد. تابع هزینه نسبی J_i تقسیم بر مربع نُرم m است."),
        equation(r"P(\mathrm{accept})=\min(1,\exp[-(J_{\rm rel,new}-J_{\rm rel,old})/T])"),
        para("پس از جستجوی تصادفی، همه نقاط به‌طور مستقل با کمترین مربعات پیمایش شدند تا کمینه شبکه بررسی شود؛ شماره مکان در هر چهار حالت با نتیجه تبرید یکسان شد."),
        table(["هزینه نهایی (SSE)", "خطای جهت (deg)", "خطای مکان (cm)", "اندیس", "حالت"], bonus_rows,
              [.25,.20,.20,.15,.20], 24, 9.5),
        table(["جهت تخمین تک‌دوقطبی", "مکان تخمین (cm)", "حالت"], [
            [vec(d["sa_direction"],4), xyz(d["sa_xyz_cm"]), PERSIAN_NAMES[d["case"]]] for d in data["cases"]
        ], [.45,.35,.20], 23, 9.5),
        figure("05_annealing_convergence.png", "شکل ۱۳. همگرایی بهترین هزینه نسبی در 15000 پیشنهاد تبرید برای هر حالت.", 153),
        para("نتیجه: خطای مکان هر چهار منبع صفر و خطای جهت در حد دقت ماشین است. این دقت ناشی از فرض تک‌دوقطبی، داده بدون نویز افزوده و استفاده از همان مدل در تولید و بازسازی است؛ برای EEG واقعی یا چند منبع تضمین نمی‌شود."),
    ])

    pages.append([
        heading("۱۲. جمع‌بندی و بازتولید نتایج"),
        para(f"در این آزمایش، مدل پیشرو سه‌لایه به‌صورت برداری در پایتون پیاده‌سازی و {latin(n)} مکان به همراه بهره سه‌جهته محاسبه شد. برای یک منبع تصادفی و سه مکان کنترل، الکترودها شبیه‌سازی شدند، چهار قله مثبت با پنجره هفت نمونه‌ای میانگین‌گیری شد و مسئله معکوس با دو روش مستقل حل شد."),
        heading("پاسخ نهایی", 2),
        table(["نتیجه", "بخش"], [
            [f"{latin(n)} نقطه، {latin('21 × '+str(3*n))} ماتریس بهره؛ مختصات الکترودها و شکل ۱", "الف و ب"],
            [f"دوقطبی شعاعی شماره {latin(r['true_index_1based'])} با مکان {latin(xyz(r['true_xyz_cm']))}", "پ"],
            ["سیگنال 21 الکترود حاصل از سطر چهارم Interictal؛ شکل ۲", "ت"],
            [f"قله‌های {latin(', '.join(map(str,peaks)))} و بردار 21‌مؤلفه‌ای m؛ شکل‌های ۳ و ۴", "ث"],
            [f"MNE: مکان {latin(xyz(r['mne_xyz_cm']))}، خطا {latin(f(r['mne_location_error_cm'],2))} cm و {latin(f(r['mne_angle_error_deg'],2))} درجه", "ج، چ، ح"],
            ["مقایسه سه منبع مرکزی، تمپورال و عمقی و بررسی خطا؛ جدول مقایسه خطاها", "خ"],
            ["تبرید شبیه‌سازی‌شده و آزمون پیمایش کامل؛ بازیابی هر چهار مکان و جهت", "د (امتیازی)"],
        ], [.81,.19], 29, 9.6),
        heading("فایل‌ها و اجرای مجدد", 2),
        para("فایل solve_hw6.py شامل همه مراحل شماره‌گذاری‌شده و بدون نیاز به MATLAB است. با قرار داشتن پوشه Codes and Data در کنار برنامه، اجرای دستور زیر نتایج و همه شکل‌ها را تولید می‌کند:"),
        ("code", "python solve_hw6.py"),
        table(["محتوا", "فایل یا پوشه"], [
            ["ماتریس بهره، مکان‌ها و مختصات الکترودها", "results/forward_model.mat, .npz"],
            ["سیگنال خام، پنجره، بردار m، تخمین MNE و جواب تک‌دوقطبی", "results/case_*.mat, .npz"],
            ["جداول خطا، بردار پتانسیل، قله‌ها و فراداده کامل", "summary.csv / electrode_means.csv / spike_peaks.csv / numerical_results.json"],
            ["تمام نمودارهای EEG، نگاشت‌های سه‌بعدی و مقایسه", "results/*.png"],
            ["منبع گزارش قابل ویرایش و تولید گزارش", "Report_HW6.tex / build_report.py"],
        ], [.44,.56], 28, 9.0),
        note("منابع مورد استفاده: دستور کار آزمایش ۶ (lab6.pdf)، سه فایل MAT و سه تابع MATLAB ارائه‌شده در آرشیو Codes and Data.rar. هیچ داده یا نرخ نمونه‌برداری فرضی جایگزین نشده است."),
    ])
    return pages


def fa_digits(value):
    return str(value).translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))


def section(title, number=None):
    return ("section", title, number)


def subsection(title, in_contents=True):
    return ("subsection", title, in_contents)


def report_pages(data):
    """Organize the existing scientific results as a formal laboratory report.

    The cover and table of contents are handled by the renderers; the content
    pages below are shared verbatim by the LaTeX and PDF versions.
    """
    raw = content(data)
    cases = {r["case"]: r for r in data["cases"]}
    r = cases["random"]
    n = data["N_sources"]
    intro = [
        section("چکیده"),
        para(f"در این آزمایش مسئله مکان‌یابی منابع مغزی از پتانسیل‌های ثبت‌شده روی سر با استفاده از مدل کروی سه‌لایه بررسی شد. با فاصله شبکه 1 سانتی‌متر، {latin(n)} مکان ممکن دوقطبی و ماتریس بهره {latin('21 × '+str(3*n))} محاسبه شد. فعالیت اسپایکی سطر چهارم Interictal.mat به یک دوقطبی نسبت داده شد و سیگنال 21 الکترود به دست آمد. با استخراج {latin(len(r['peak_samples_1based']))} قله مثبت و میانگین‌گیری پنجره‌های هفت نمونه‌ای، مسئله معکوس به روش برآورد کمینه‌هنجار (MNE) و در بخش امتیازی به روش تبرید شبیه‌سازی‌شده حل شد. در حالت تصادفی خطای مکانی روش MNE برابر {latin(f(r['mne_location_error_cm'],2))} سانتی‌متر و خطای جهت برابر {latin(f(r['mne_angle_error_deg'],2))} درجه بود. مقایسه منابع مرکزی، تمپورال و عمقی نشان داد که MNE برای مکان مرکزی عملکرد بهتری دارد. در شبیه‌سازی بدون نویز و با فرض تک‌دوقطبی، جستجوی پارامتری مکان و جهت هر چهار منبع را بازیابی کرد."),
        section("هدف و داده‌های آزمایش"),
        raw[0][1],
        *raw[0][3:8],
    ]

    prefixes = [
        [section("مدل پیشرو و هندسه سر", 1), subsection("(الف و ب) شبکه نقاط دوقطبی، الکترودها و ماتریس بهره")],
        [section("شبیه‌سازی و پردازش سیگنال EEG", 2), subsection("(ت) تولید پتانسیل زمانی الکترودها")],
        [subsection("(ث) استخراج قله‌های مثبت و میانگین‌گیری")],
        [subsection("نگاشت رنگی و پتانسیل میانگین")],
        [section("حل مسئله معکوس با روش کمینه‌هنجار (MNE)", 3), subsection("(ج، چ و ح) تخمین مکان و جهت منبع")],
        [section("مقایسه موقعیت و جهت منابع مغزی", 4), subsection("(خ) دوقطبی کورتکس مرکزی")],
        [subsection("دوقطبی کورتکس تمپورال")],
        [subsection("دوقطبی عمقی")],
        [subsection("مقایسه نتایج مکان‌یابی")],
        [section("(د، امتیازی) مدل پارامتری تک‌دوقطبی", 5)],
        [section("بحث، نتیجه‌گیری و بازتولید نتایج", 6)],
    ]
    pages = [intro]
    for prefix, body in zip(prefixes, raw[1:]):
        page = list(prefix)
        for block in body[1:]:
            if block[0] == "heading":
                _, name, _ = block
                if name == "منبع تصادفی با جهت شعاعی":
                    page.append(subsection("(پ) منبع تصادفی با جهت شعاعی"))
                else:
                    page.append(subsection(name, False))
            else:
                page.append(block)
        pages.append(page)

    # Captions use the same traditional booktabs format as the previous report.
    captions = iter([
        "فایل‌های اصلی و ابعاد داده‌های بررسی‌شده",
        "پارامترهای مدل کروی سه‌لایه سر",
        "قله‌های مثبت و پنجره‌های هفت نمونه‌ای در حالت تصادفی",
        "میانگین پتانسیل 21 الکترود در چهار وضعیت منبع (a.u.)",
        "مقایسه مکان و جهت واقعی و تخمین MNE در حالت تصادفی",
        "نتایج مکان‌یابی دوقطبی کورتکس مرکزی",
        "نتایج مکان‌یابی دوقطبی کورتکس تمپورال",
        "نتایج مکان‌یابی دوقطبی عمقی",
        "مقایسه خطای مکانی و زاویه‌ای روش MNE در چهار حالت",
        "دامنه بیشینه تخمین و میزان باقیمانده پتانسیل",
        "خطا و تابع هزینه روش پارامتری تک‌دوقطبی",
        "مکان و جهت بازیابی‌شده با روش تبرید شبیه‌سازی‌شده",
        "خلاصه پاسخ بخش‌های دستور کار",
        "فایل‌های خروجی و راهنمای بازتولید نتایج",
    ])
    result = []
    for page in pages:
        blocks = []
        for block in page:
            if block[0] == "table":
                block = (*block, next(captions))
            elif block[0] == "figure":
                _, name, caption, height = block
                caption = re.sub(r"^شکل\s+[۰-۹0-9]+\.\s*", "", caption)
                # Give dense two-figure pages enough room while keeping labels legible.
                if name in ("eeg_central.png", "eeg_temporal.png", "eeg_deep.png"):
                    height = 265
                block = ("figure", name, caption, height)
            blocks.append(block)
        result.append(blocks)
    assert next(captions, None) is None, "A table caption is missing."
    return result


# --------------------------- PDF renderer ---------------------------------

MARK = re.compile(r"\[\[(.*?)\]\]", re.S)
HAS_RTL = re.compile(r"[\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff]")


def logical_text(s):
    return MARK.sub(lambda m: m.group(1), str(s))


def visual(s):
    text = str(s)
    if not HAS_RTL.search(text):
        return logical_text(text)
    # LRE/PDF protects marked coordinates, units, filenames, and numbers.
    text = MARK.sub(lambda m: "\u202a" + m.group(1) + "\u202c", text)
    return get_display(arabic_reshaper.reshape(text), base_dir="R")


def measure(s, font, size):
    return pdfmetrics.stringWidth(visual(s), font, size)


def wrap(s, width, font, size):
    """Wrap the logical text before shaping, so each RTL line reads correctly."""
    # A Latin marker with internal spaces acts as one token and remains joined
    # to adjacent punctuation, e.g. "(... [[T7]])." cannot orphan the parenthesis.
    tokens = re.findall(r"(?:\[\[.*?\]\]|[^\s\[]|\[(?!\[))+", str(s))
    if not tokens:
        return [""]
    lines, current = [], ""
    for token in tokens:
        test = (current + " " + token).strip()
        if current and measure(test, font, size) > width:
            lines.append(current)
            current = token
        else:
            current = test
    if current:
        lines.append(current)
    return lines


class PdfReport:
    """A traditional, Persian, A4 laboratory report with a title page."""

    def __init__(self, path):
        self.path = path
        self.w, self.h = A4
        self.left = 20 * 72 / 25.4
        self.right = self.w - self.left
        self.width = self.right - self.left
        self.bottom = 53
        pdfmetrics.registerFont(TTFont("Persian", str(FONT_DIR / "XB Niloofar.ttf")))
        pdfmetrics.registerFont(TTFont("PersianBold", str(FONT_DIR / "XB NiloofarBd.ttf")))
        self.cv = canvas.Canvas(str(self.path), pagesize=A4, pageCompression=1)
        self.cv.setTitle(TITLE)
        self.cv.setSubject("Three-shell EEG forward model and source localization")
        self.cv.setAuthor(AUTHOR_EN)
        self.page_no = 0
        self.table_no = 0
        self.figure_no = 0

    def cover(self):
        """Match the university title-page arrangement of the earlier reports."""
        center = self.w / 2
        logo = ImageReader(str(LOGO))
        iw, ih = logo.getSize()
        dw = 32 * 72 / 25.4
        dh = dw * ih / iw
        self.cv.drawImage(logo, center - dw / 2, self.h - 85 - dh, dw, dh, mask="auto")

        def centered(s, down, size, bold=False, x=center):
            self.cv.setFont("PersianBold" if bold else "Persian", size)
            self.cv.setFillColor(INK)
            self.cv.drawCentredString(x, self.h - down, visual(s))

        centered(UNIVERSITY, 214, 16.5, True)
        centered(COURSE, 247, 13.5)
        centered("گزارش آزمایش ششم", 314, 14.0)
        centered("مکان‌یابی منابع مغزی", 351, 21.0, True)
        centered("مدل کروی سه‌لایه و حل معکوس EEG", 382, 17.0, True)
        centered("شبیه‌سازی پتانسیل الکترودها و برآورد مکان و جهت دوقطبی", 411, 13.3)
        centered("تهیه‌کنندگان", 484, 15.0, True)
        for (name, student_id), x in zip(STUDENTS, (center + 98, center - 98)):
            centered(name, 530, 13.0, True, x)
            centered("کد دانشجویی: " + latin(student_id), 552, 12.2, False, x)
        centered("استاد درس: " + INSTRUCTOR, 662, 14.0, True)
        centered(TERM, 704, 13.6)
        self.cv.showPage()

    def start_page(self):
        self.page_no += 1
        self.cv.bookmarkPage(f"body-{self.page_no}")
        self.cv.setFont("Persian", 10.8)
        self.cv.setFillColor(BLUE)
        self.cv.drawString(self.left, self.h - 24, visual(COURSE))
        self.cv.drawRightString(self.right, self.h - 24, visual(SHORT_TITLE))
        self.cv.setStrokeColor(INK)
        self.cv.setLineWidth(.4)
        self.cv.line(self.left, self.h - 38, self.right, self.h - 38)
        self.cv.setFillColor(INK)
        self.cv.setFont("Persian", 11)
        self.cv.drawCentredString(self.w / 2, 30, fa_digits(self.page_no))
        self.y = self.h - 59

    def need(self, height):
        if self.y - height < self.bottom:
            raise RuntimeError(f"Page {self.page_no}: content would overflow by {self.bottom - self.y + height:.1f} pt")

    def paragraph(self, s, size=11.9, leading=16.6, color=INK, font="Persian", space=5.5, indent=0):
        width = self.width - indent
        lines = wrap(s, width, font, size)
        self.need(len(lines) * leading + space)
        self.cv.setFont(font, size)
        self.cv.setFillColor(color)
        for idx, line in enumerate(lines):
            shaped = visual(line)
            baseline = self.y - size
            # Justify the non-final line, as LaTeX does; the final line is RTL.
            words = shaped.split()
            widths = [pdfmetrics.stringWidth(word, font, size) for word in words]
            count = len(words) - 1
            gap = (width - sum(widths)) / count if count else 0
            # Position the already-shaped visual words explicitly. PDF word
            # spacing with dynamic TrueType subsets can otherwise be excessive.
            if idx < len(lines) - 1 and count >= 2 and 0 < gap < size * 1.15:
                x = self.left
                for word, word_width in zip(words, widths):
                    self.cv.drawString(x, baseline, word)
                    x += word_width + gap
            else:
                self.cv.drawRightString(self.right - indent, baseline, shaped)
            self.y -= leading
        self.y -= space

    def header(self, s, level=1):
        size = 16.3 if level == 1 else 13.3
        lead = 22 if level == 1 else 18
        gap = 9 if level == 1 else 5.2
        lines = wrap(s, self.width, "PersianBold", size)
        self.need(len(lines) * lead + gap)
        self.cv.setFont("PersianBold", size)
        self.cv.setFillColor(INK)
        for line in lines:
            self.cv.drawRightString(self.right, self.y - size, visual(line))
            self.y -= lead
        self.y -= gap

    def note(self, s):
        self.paragraph("نکته: " + s)

    def equation(self, expr):
        stream = io.BytesIO()
        math_to_image("$" + expr + "$", stream, dpi=270, format="png", color="#000000")
        stream.seek(0)
        im = ImageReader(stream)
        iw, ih = im.getSize()
        scale = min(self.width / iw, 72 / 270 * 1.12)
        dw, dh = iw * scale, ih * scale
        self.need(dh + 10)
        self.cv.drawImage(im, self.left + (self.width - dw) / 2, self.y - dh, dw, dh, mask="auto")
        self.y -= dh + 10

    def code(self, text):
        self.need(23)
        self.cv.setFont("Courier", 10.5)
        self.cv.setFillColor(INK)
        self.cv.drawString(self.left + 6, self.y - 11, text)
        self.y -= 23

    def caption(self, s, size=10.8, space=5):
        lines = wrap(s, self.width, "Persian", size)
        self.need(len(lines) * 14 + space)
        self.cv.setFont("Persian", size)
        self.cv.setFillColor(INK)
        for line in lines:
            self.cv.drawCentredString(self.w / 2, self.y - size, visual(line))
            self.y -= 14
        self.y -= space

    def table(self, headers, rows, widths, row_height, font_size, title):
        self.table_no += 1
        cap = f"جدول {fa_digits(self.table_no)}: {title}"
        ws = [self.width * x for x in widths]
        fs = font_size + .8
        leading = fs + 2.0
        heights = []
        allrows = [headers] + rows
        for i, row in enumerate(allrows):
            font = "PersianBold" if i == 0 else "Persian"
            count = max(len(wrap(str(cell), ww - 6, font, fs)) for cell, ww in zip(row, ws))
            padding = 2.7 if row_height < 18 else 4.5
            heights.append(max(row_height * .78, count * leading + padding))
        self.need(sum(heights) + 16 * len(wrap(cap, self.width, "Persian", 10.8)) + 12)
        self.caption(cap)
        top = self.y
        self.cv.setStrokeColor(INK)
        self.cv.setLineWidth(.7)
        self.cv.line(self.left, top, self.right, top)
        for i, (row, rh) in enumerate(zip(allrows, heights)):
            font = "PersianBold" if i == 0 else "Persian"
            self.cv.setFont(font, fs)
            self.cv.setFillColor(INK)
            x = self.left
            for cell, ww in zip(row, ws):
                lines = wrap(str(cell), ww - 6, font, fs)
                first = top - (rh - (len(lines) - 1) * leading) / 2 - fs * .31
                for li, line in enumerate(lines):
                    self.cv.drawCentredString(x + ww / 2, first - li * leading, visual(line))
                x += ww
            top -= rh
            if i == 0:
                self.cv.setLineWidth(.4)
                self.cv.line(self.left, top, self.right, top)
        self.cv.setLineWidth(.7)
        self.cv.line(self.left, top, self.right, top)
        self.y = top - 9

    def figure(self, name, caption, max_height):
        self.figure_no += 1
        cap = "شکل " + fa_digits(self.figure_no) + ": " + caption
        im = ImageReader(str(RESULTS / name))
        iw, ih = im.getSize()
        scale = min(self.width * .97 / iw, max_height / ih)
        dw, dh = iw * scale, ih * scale
        self.need(dh + len(wrap(cap, self.width, "Persian", 10.8)) * 14 + 10)
        self.cv.drawImage(im, self.left + (self.width - dw) / 2, self.y - dh, dw, dh, mask="auto")
        self.y -= dh + 4
        self.caption(cap, space=6)

    def contents(self, pages):
        self.start_page()
        self.header("فهرست مطالب")
        for i, page in enumerate(pages):
            number = 1 if i == 0 else i + 2
            for kind, *args in page:
                if kind == "section":
                    title, sec = args
                    text = (fa_digits(sec) + "   " if sec is not None else "") + title
                    font, size, gap, indent = "PersianBold", 12.0, 23, 0
                elif kind == "subsection" and args[1]:
                    text = args[0]
                    font, size, gap, indent = "Persian", 11.6, 18, 14
                else:
                    continue
                self.need(gap)
                x = self.right - indent
                baseline = self.y - size
                self.cv.setFillColor(BLUE)
                self.cv.setFont(font, size)
                self.cv.drawRightString(x, baseline, visual(text))
                self.cv.setFont("Persian", 11.3)
                self.cv.setFillColor(INK)
                self.cv.drawString(self.left, baseline, fa_digits(number))
                end = x - measure(text, font, size) - 8
                if kind == "subsection" and end > self.left + 31:
                    self.cv.setStrokeColor(INK)
                    self.cv.setLineWidth(.6)
                    self.cv.setDash(.7, 3.8)
                    self.cv.line(self.left + 25, baseline + 2.3, end, baseline + 2.3)
                    self.cv.setDash()
                self.cv.linkRect("", f"body-{number}", (self.left, baseline - 3, self.right, baseline + size), relative=0, thickness=0)
                self.y -= gap
        self.cv.showPage()

    def render(self, pages):
        self.cover()
        for i, page in enumerate(pages):
            self.start_page()
            for b in page:
                kind, *args = b
                if kind == "section":
                    title, number = args
                    self.header((fa_digits(number) + "   " if number is not None else "") + title)
                elif kind == "subsection": self.header(args[0], 2)
                elif kind == "para": self.paragraph(*args)
                elif kind == "note": self.note(*args)
                elif kind == "equation": self.equation(*args)
                elif kind == "table": self.table(*args)
                elif kind == "figure": self.figure(*args)
                elif kind == "code": self.code(*args)
                else: raise ValueError(kind)
            print(f"Report page {self.page_no:02d}: bottom of content y={self.y:.1f}")
            self.cv.showPage()
            if i == 0:
                self.contents(pages)
        self.cv.save()


# ---------------------------- LaTeX renderer -------------------------------

def tex_escape(s):
    mapping = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
               "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(mapping.get(ch, ch) for ch in str(s))


def tex_text(s):
    chunks = []
    start = 0
    for m in MARK.finditer(str(s)):
        chunks.append(tex_escape(str(s)[start:m.start()]))
        chunks.append(r"\lr{" + tex_escape(m.group(1)) + "}")
        start = m.end()
    chunks.append(tex_escape(str(s)[start:]))
    return "".join(chunks)


def tex_cell(s):
    if HAS_RTL.search(str(s)):
        # The surrounding XePersian p-column is already RTL and can break lines.
        return tex_text(s)
    value = logical_text(s)
    escaped = tex_escape(value)
    if len(value) > 35 and " " in value:
        return r"\lr{\parbox[c]{\linewidth}{\centering " + escaped + "}}"
    return r"\lr{" + escaped + "}"


def save_tex(pages, path):
    preamble = r"""% !TeX program = xelatex
% University laboratory report; all data, plots and values come from solve_hw6.py.
% Compile twice from HW6: xelatex -interaction=nonstopmode Report_HW6.tex
\documentclass[11pt,a4paper]{article}
\usepackage[a4paper,top=22mm,bottom=21mm,left=20mm,right=20mm,headheight=24pt]{geometry}
\usepackage{graphicx,booktabs,array,tabularx,longtable}
\usepackage{amsmath,amssymb,mathtools}
\usepackage{float,caption}
\usepackage{fancyhdr}
\usepackage{xcolor}
\usepackage{hyperref}
\usepackage{setspace}
\usepackage{xepersian}
% The bundled XB Niloofar fonts match the earlier laboratory reports.
\IfFileExists{fonts/XB Niloofar.ttf}{
  \settextfont[Path=fonts/,Scale=1.06,BoldFont={XB NiloofarBd.ttf},
    ItalicFont={XB NiloofarIt.ttf},BoldItalicFont={XB NiloofarBdIt.ttf}]{XB Niloofar.ttf}
  \setlatintextfont[Path=fonts/,Scale=1.06,BoldFont={XB NiloofarBd.ttf},
    ItalicFont={XB NiloofarIt.ttf},BoldItalicFont={XB NiloofarBdIt.ttf}]{XB Niloofar.ttf}
  \setdigitfont[Path=fonts/,BoldFont={XB NiloofarBd.ttf},
    ItalicFont={XB NiloofarIt.ttf},BoldItalicFont={XB NiloofarBdIt.ttf}]{XB Niloofar.ttf}
}{
  \settextfont[Scale=1.06]{XB Niloofar}
  \setlatintextfont[Scale=1.06]{XB Niloofar}
  \setdigitfont{XB Niloofar}
}
\definecolor{headnavy}{HTML}{19364F}
\definecolor{accent}{HTML}{087D9B}
\hypersetup{colorlinks=true,linkcolor=headnavy,urlcolor=accent,
  pdfauthor={Reza Kazemini Moghaddam and Mohammad Reza Mahdavi},
  pdftitle={HW6 EEG source localization report},pdfsubject={EEG three-shell forward model and inverse problem}}
\setlength{\parindent}{0pt}
\setlength{\parskip}{4pt}
\setlength{\tabcolsep}{3pt}
\emergencystretch=2em
\linespread{1.13}
\captionsetup{font=small,labelfont=bf,justification=centering,skip=5pt}
\renewcommand{\arraystretch}{1.22}
\newcommand{\eng}[1]{\lr{#1}}
\newcommand{\questionheading}[1]{\subsection*{#1}\addcontentsline{toc}{subsection}{#1}}
\newcommand{\reportnote}[1]{\par\noindent\textbf{نکته:} #1\par}
\newcommand{\reportfig}[3]{\begin{figure}[H]\centering
  \includegraphics[width=.97\linewidth,height=#2pt,keepaspectratio]{results/#1}
  \caption{#3}\label{fig:#1}\end{figure}}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[R]{\small\color{headnavy} آزمایش ششم: مکان‌یابی منابع مغزی}
\fancyhead[L]{\small\color{headnavy} آزمایشگاه پردازش سیگنال و تصاویر پزشکی}
\fancyfoot[C]{\small\thepage}
\renewcommand{\headrulewidth}{.4pt}
\renewcommand{\footrulewidth}{0pt}
\setcounter{tocdepth}{2}
\begin{document}
\thispagestyle{empty}
\begin{center}
\vspace*{2mm}
\includegraphics[width=32mm]{assets/sharif_logo_clean.png}
\vspace{8mm}

{\Large\bfseries دانشگاه صنعتی شریف}\par
\vspace{4mm}
{\large آزمایشگاه پردازش سیگنال و تصاویر پزشکی}\par
\vspace{17mm}
{\large گزارش آزمایش ششم}\par
\vspace{4mm}
{\LARGE\bfseries مکان‌یابی منابع مغزی}\par
\vspace{3mm}
{\Large\bfseries مدل کروی سه‌لایه و حل معکوس \eng{EEG}}\par
\vspace{4mm}
{\large شبیه‌سازی پتانسیل الکترودها و برآورد مکان و جهت دوقطبی}\par
\vspace{18mm}
{\large\bfseries تهیه‌کنندگان}\par
\vspace{8mm}
\begin{tabular}{c@{\hspace{28mm}}c}
\bfseries رضا کاظمینی مقدم & \bfseries محمد رضا مهدوی \\
کد دانشجویی: \eng{401102361} & کد دانشجویی: \eng{401102637}
\end{tabular}\par
\vspace{32mm}
{\large استاد درس: \textbf{مرضیه برکات}}\par
\vspace{7mm}
{\large پاییز ۱۴۰۵}\par
\vfill
\end{center}
\clearpage
\setcounter{page}{1}
"""
    lines = [preamble]
    table_no = 0
    for i, page in enumerate(pages):
        if i:
            lines.append(r"\clearpage")
        for kind, *args in page:
            if kind == "section":
                title, number = args
                title = tex_text(title)
                if number is None:
                    lines.extend([r"\section*{" + title + "}", r"\addcontentsline{toc}{section}{" + title + "}"])
                else:
                    lines.append(r"\section{" + title + "}")
            elif kind == "subsection":
                title, in_contents = args
                command = r"\questionheading" if in_contents else r"\subsubsection*"
                lines.append(command + "{" + tex_text(title) + "}")
            elif kind == "para": lines.append(tex_text(args[0]) + "\n")
            elif kind == "note": lines.append(r"\reportnote{" + tex_text(args[0]) + "}")
            elif kind == "equation": lines.append(r"\[" + args[0] + r"\]")
            elif kind == "figure":
                name, caption, height = args
                lines.append(r"\reportfig{" + name + "}{" + str(height) + "}{" + tex_text(caption) + "}")
            elif kind == "code":
                lines.append(r"\begin{LTR}\texttt{" + tex_escape(args[0]) + r"}\end{LTR}")
            elif kind == "table":
                headers, rows, widths, row_height, font_size, caption = args
                table_no += 1
                # The arrays store physical left-to-right column order; XePersian
                # tabular runs right-to-left, so reverse the columns for TeX.
                cols = "".join(r">{\centering\arraybackslash}p{" + f"{w*.88:.3f}" + r"\linewidth}" for w in reversed(widths))
                lines.append(r"\begin{table}[H]\centering")
                lines.append(r"\caption{" + tex_text(caption) + r"}\label{tab:" + str(table_no) + "}")
                lines.append(r"\fontsize{"+f"{font_size+.6:.1f}"+r"}{"+f"{font_size+2.8:.1f}"+r"}\selectfont")
                if row_height < 18:
                    lines.append(r"\renewcommand{\arraystretch}{1.08}")
                lines.append(r"\begin{tabular}{" + cols + r"}\toprule")
                lines.append(" & ".join(r"\textbf{"+tex_cell(h)+"}" for h in reversed(headers)) + r" \\ \midrule")
                lines.extend(" & ".join(tex_cell(cell) for cell in reversed(row)) + r" \\" for row in rows)
                lines.append(r"\bottomrule\end{tabular}\end{table}")
        if i == 0:
            lines.extend([r"\clearpage", r"\begingroup\small\setlength{\parskip}{0pt}", r"\tableofcontents", r"\endgroup"])
        lines.append("")
    lines.append(r"\end{document}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=REPORT, help="Directory for the resulting report files")
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    data = json.loads((RESULTS / "numerical_results.json").read_text(encoding="utf-8"))
    if data["source_row_1based"] != 4 or data["seed"] != 42:
        raise ValueError("This report describes the default assignment experiment. Run python solve_hw6.py with its defaults first.")
    pages = report_pages(data)
    tex_path = args.out_dir / OUT_TEX.name
    pdf_path = args.out_dir / OUT_PDF.name
    save_tex(pages, tex_path)
    PdfReport(pdf_path).render(pages)
    print(f"Wrote {tex_path} and {pdf_path}")


if __name__ == "__main__":
    main()
