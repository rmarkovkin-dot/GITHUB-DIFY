import os, sys, argparse, math, re
import os as _os, sys as _sys

_p = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
if _p not in _sys.path:
    _sys.path.insert(0, _p)

import pandas as pd
import numpy as np
from scripts.normalizer import canonicalize_sku
from scripts.utils import send_google_log, match_sales_by_query

# === GROUP_CANON (2026-12-11): канонические снэк-группы G1+G2 ===
SNACK_CANONS = {'арахис', 'сыр', 'рыба', 'мясо', 'сухари/гренки',
                'чипсы', 'семечки/кукуруза', 'детство'}
EXCLUDE_G = ('розлив', 'стекло', 'тара', 'напитк', 'маркирован', 'морава',
             'воронеж', 'бавария', 'легион', 'феникс', 'регион торг', 'новая позиция')
DET_M = ['чупа', 'конфет', 'мармелад', 'карамель', 'кукурузные палочки', 'зефир',
         'бургер стар', 'm&m', 'киндер', 'kinder', 'чокопай', 'орбит', 'orbit',
         'love is', 'мороженка', 'шокоприз', 'горшочек', 'леденец', 'антистресс',
         'шнеллер', 'gummy', 'лучистик', 'фрутоняня', 'агуша', 'фруто-няня',
         'fruto nanny', 'малышам', 'сказочный патруль', 'синий трактор',
         'щенячий патруль', 'три кота', 'барбоскины', 'герои в масках',
         'черепашки', 'холодное сердце', 'миньоны', 'монстры', 'бравл старс',
         'бравл старc', 'маша и медведь', 'спайдермен', 'человек-паук', 'халк',
         'бэтмен', 'лол конфетти', 'нутелла', 'nutella', 'баунти', 'bounty',
         'сникерс', 'snickers', 'марс', 'mars', 'твикс', 'twix', 'milky way',
         'milkyway', 'дирол', 'dirol', 'ментос', 'mentos', 'тик-так', 'tic tac',
         'фруттелла', 'fruttell', 'жевательн', 'драже', 'сладкая вата',
         'маршмеллоу', 'яйцо с сюрпризом', 'яйцо антистресс', 'карамель с игрушкой',
         'леденец-трость', 'леденец петушок', 'вкусно сок', 'сок лучистик']
CORN_M = ['шарики хрустящие', 'сырball', 'кукурузные шарики', 'жареная кукуруза',
          'кукуруза жареная', 'семечк', 'подсолнеч', 'тыквенные семечки']
NUT_M = ['арахис', 'фисташк', 'кешью', 'миндаль', 'фундук', 'грецкий орех']
MEAT_M = ['чипсы мясные', 'чипсы из свинины', 'чипсы из курицы', 'карпаччо из курицы',
          'карпаччо из свинины', 'уши к пиву', 'уши свиные', 'кнутики',
          'колбаски мясные', 'мясные колбаски', 'мясные мини', 'строганина',
          'свинина', 'говядина', 'конина', 'оленина', 'медвеж', 'кабан', 'утин',
          'гусин', 'курин', 'куриц', 'индейк', 'грудинк', 'шейка', 'вырезка',
          'пастрома', 'суджук', 'бастурма', 'сервелат', 'салями', 'пепперони',
          'краковская', 'охотничьи колбаски', 'кабанчики', 'мясо', 'сало ',
          'сало-', 'жареное сало', 'корейка', 'рулет', 'грудка', 'шпикачки',
          'шпик', 'сальце', 'колбаса', 'колбаски', 'сосиски', 'сардельки',
          'джерки', 'jerky', 'билтонг', 'biltong', 'чоризо', 'fuets', 'фует']
FISH_M = ['рыб', 'лосос', 'семг', 'форел', 'горбуш', 'нерк', 'кижуч', 'чавыч',
          'тунец', 'скумбр', 'ставрид', 'сельд', 'вобл', 'таран', 'лещ', 'щук',
          'судак', 'минта', 'путасс', 'треск', 'камбал', 'хек', 'окун', 'ерш',
          'чехон', 'амур', 'жерех', 'янтарн', 'полосатик', 'кальмар', 'креветк',
          'краб', 'миди', 'устриц', 'анчоус', 'мойв', 'тюльк', 'кильк', 'хамс',
          'икра', 'щупальц', 'соломк', 'нарезк', 'спинк', 'брюшк', 'теша',
          'боковник', 'балык', 'хребт', 'плавник', 'пятачк', 'стружк', 'царапун',
          'улитк', 'лягуш', 'зубатк', 'палтус', 'маслян', 'серег', 'океан',
          'moreman', 'мореман', 'русское море', 'сунгур', 'рыбная слобода',
          'aqua union', 'флотские', 'адмиральские', 'приморские', 'кубанская',
          'сладкая рыбка', 'сладорыбка', 'рыбка к пиву', 'coral', 'сом', 'кета']
CRUMB_M = ['сухар', 'гренки', 'крутон', 'бородин']
CHIP_M = ['чипсы', 'луковые кольца', 'крекер', 'рисовые']
CHEESE_M = ['чечил', 'cheese', 'сыр коса', 'сыр нити', 'пряд', 'косичка', 'шнур',
            'веревочка', 'узелки', 'витой']
CANON_ALIAS = {
    'арахис': 'арахис', 'арахис и орехи': 'арахис', 'орехи': 'арахис',
    'сыр': 'сыр', 'сыры': 'сыр',
    'рыба': 'рыба', 'рыб': 'рыба', 'рыба снеки': 'рыба', 'рыбные снеки': 'рыба',
    'рыбные снеки и рыба': 'рыба',
    'мясо': 'мясо', 'мяс': 'мясо', 'мясные снеки': 'мясо',
    'сухар': 'сухари/гренки', 'сухари': 'сухари/гренки', 'грен': 'сухари/гренки',
    'гренки': 'сухари/гренки', 'сухари/гренки': 'сухари/гренки',
    'гренки и сухарики': 'сухари/гренки',
    'чипсы': 'чипсы', 'чипс': 'чипсы',
    'семеч': 'семечки/кукуруза', 'семечки': 'семечки/кукуруза',
    'кукуруз': 'семечки/кукуруза', 'кукуруза': 'семечки/кукуруза',
    'семечки и кукуруза': 'семечки/кукуруза',
    'дет': 'детство', 'детств': 'детство', 'детство': 'детство', 'детское': 'детство',
}
STRATEGIC_KIDS = [
    'лучистик', 'crazy sushi', 'шокоприз', 'мороженка', 'горшочек прикольный'
]

def norm_str(s):
    return re.sub(r'\s+', ' ', str(s).strip().lower().replace('"', '').replace("'", ''))

def _grams(n):
    return re.sub(r'(\d)\s*(?:г|гр)\.?(?=\s|$|\.)', r'\1г', n)

def determine_unit(name, cat_unit):
    """Строгое разделение штучных упаковок и развесного товара"""
    n = _grams(norm_str(name))
    u = str(cat_unit).lower().strip()
    if any(x in n for x in ['15г', '24г', '45г', '50г', '60г', '70г', '75г', '80г',
                            '85г', '90г', '95г', '100г', '130г', 'стакан', 'пакет',
                            'пачка', 'в/у', 'в\\у']):
        if 'карпаччо' not in n or '75г' in n:
            return 'шт'
    if u in ['шт', 'шт.', 'упак']:
        return 'шт'
    return 'кг'

def get_broad_category(name, group):
    """Каноническая снэк-группа G1+G2. Порядок проверок = приоритет имени над
    группой источника; вкусовые маркеры ('вкус') не переводят позицию в мясо/рыбу."""
    n = norm_str(name)
    g = norm_str(group)
    if 'дет' in g or any(k in n for k in DET_M):
        return 'детство'
    if any(k in n for k in CORN_M) or 'семечк' in g or 'кукуруз' in g:
        return 'семечки/кукуруза'
    if any(k in n for k in NUT_M) or 'арахис' in g:
        return 'арахис'
    if 'мясо' in g or ('вкус' not in n and any(k in n for k in MEAT_M)):
        return 'мясо'
    if any(k in g for k in ['сухар', 'гренки']) or any(k in n for k in CRUMB_M):
        return 'сухари/гренки'
    if 'рыб' in g or 'рыба' in g or ('вкус' not in n and any(k in n for k in FISH_M)):
        return 'рыба'
    if 'чипсы' in g or any(k in n for k in CHIP_M):
        return 'чипсы'
    if 'сыр' in g or n.startswith('сыр') or any(k in n for k in CHEESE_M):
        return 'сыр'
    if any(x in g for x in EXCLUDE_G):
        return None
    return g if g in SNACK_CANONS else None

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--group", type=str, default="", help="Фильтр по группе или SKU")
    parser.add_argument("--days", type=int, default=14, help="Горизонт заказа в днях")
    args = parser.parse_args()

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    query = args.group.strip().lower()
    send_google_log("NETWORK_AUDIT", f"Аудит закупщика: {query if query else 'общий'}")

    def get_path(fname):
        p1 = os.path.join(base_dir, fname)
        if os.path.exists(p1): return p1
        p2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), fname)
        if os.path.exists(p2): return p2
        return fname

    s1, s2 = get_path('sales.xlsx'), get_path('sales_g2.xlsx')
    sales_dfs = []
    if os.path.exists(s1): sales_dfs.append(pd.read_excel(s1, header=1))
    if os.path.exists(s2): sales_dfs.append(pd.read_excel(s2, header=1))
    if not sales_dfs:
        print("ERR|Файлы продаж не найдены")
        return

    df_sales = pd.concat(sales_dfs, ignore_index=True)
    df_sales['Наименование'] = df_sales['Наименование'].astype(str).str.strip()
    df_sales['МАГАЗИН'] = df_sales['МАГАЗИН'].astype(str).str.strip()
    df_sales['Количество'] = pd.to_numeric(df_sales['Количество'], errors='coerce').fillna(0)
    df_sales = df_sales[df_sales['Количество'] > 0].copy()

    c1, c2 = get_path('catalog.xlsx'), get_path('catalog_g2.xlsx')
    cat_dfs = []
    if os.path.exists(c1): cat_dfs.append(pd.read_excel(c1))
    if os.path.exists(c2): cat_dfs.append(pd.read_excel(c2))

    cat_map_grp = {}
    cat_map_unit = {}
    if cat_dfs:
        df_cat = pd.concat(cat_dfs, ignore_index=True)
        df_cat['Наименование'] = df_cat['Наименование'].astype(str).str.strip()
        df_cat['Группа товара'] = df_cat['Группа товара'].astype(str).str.strip()
        df_cat['Единица измерения'] = df_cat.get('Единица измерения', pd.Series()).fillna('').astype(str).str.strip().str.lower()
        for _, r in df_cat.drop_duplicates('Наименование').iterrows():
            k = norm_str(r['Наименование'])
            cat_map_grp[k] = r['Группа товара']
            cat_map_unit[k] = r['Единица измерения']

    df_sales['norm_k'] = df_sales['Наименование'].map(norm_str)
    df_sales['Группа товара'] = df_sales['norm_k'].map(cat_map_grp).fillna('')
    df_sales['raw_unit'] = df_sales['norm_k'].map(cat_map_unit).fillna('')
    df_sales['Canon_SKU'] = df_sales['Наименование'].map(canonicalize_sku)
    df_sales['Ед'] = df_sales.apply(lambda r: determine_unit(r['Canon_SKU'], r['raw_unit']), axis=1)
    df_sales['Broad_Grp'] = df_sales.apply(
        lambda r: get_broad_category(r['Canon_SKU'], r['Группа товара']), axis=1)

    # Скоуп закупщика: только канонические снэк-группы (пиво/стекло/тара отсекаются)
    df = df_sales[df_sales['Broad_Grp'].isin(SNACK_CANONS)].copy()

    if query:
        canon = CANON_ALIAS.get(query)
        if canon:
            df = df[df['Broad_Grp'] == canon].copy()
        else:
            df = df[
                df['Broad_Grp'].str.contains(query, na=False) |
                df['Группа товара'].str.lower().str.contains(query, na=False) |
                df['Canon_SKU'].str.lower().str.contains(query, na=False) |
                match_sales_by_query(df, args.group)
            ].copy()

    if df.empty:
        print("ERR|Нет данных по запрошенной группе")
        return

    all_stores = sorted(df_sales['МАГАЗИН'].unique())
    total_stores_cnt = len(all_stores) if all_stores else 14

    sku_agg = df.groupby(['Canon_SKU', 'Ед'], as_index=False).agg(
        Продажи=('Количество', 'sum'),
        Охват=('МАГАЗИН', 'nunique')
    )

    df_pcs = sku_agg[sku_agg['Ед'] == 'шт']
    df_kg = sku_agg[sku_agg['Ед'] == 'кг']
    tot_pcs = df_pcs['Продажи'].sum()
    rate_pcs = tot_pcs / 30.0
    tot_kg = df_kg['Продажи'].sum()
    rate_kg = tot_kg / 30.0
    active_stores = df['МАГАЗИН'].nunique()

    print(f"ПЕРИОД|{args.days}")
    print(f"СВОДКА|{int(round(tot_pcs))}|{rate_pcs:.1f}|{tot_kg:.1f}|{rate_kg:.2f}|{active_stores}")

    print("ЛИДЕРЫ_А")
    for sub_df, unit, tot_vol in [(df_pcs, 'шт', tot_pcs), (df_kg, 'кг', tot_kg)]:
        if tot_vol <= 0: continue
        sorted_sub = sub_df.sort_values('Продажи', ascending=False).reset_index(drop=True)
        sorted_sub['cumsum'] = sorted_sub['Продажи'].cumsum()
        top_a = sorted_sub[(sorted_sub['cumsum'] - sorted_sub['Продажи'] < 0.8 * tot_vol) | (sorted_sub['cumsum'] <= 0.8 * tot_vol)]
        if len(top_a) < 3 and len(sorted_sub) >= 3:
            top_a = sorted_sub.head(3)
        for _, r in top_a.iterrows():
            daily_rate = r['Продажи'] / 30.0
            order_14 = (daily_rate * args.days) * 1.15
            ord_str = f"{int(math.ceil(order_14))}" if unit == 'шт' else f"{order_14:.2f}"
            rate_str = f"{daily_rate:.1f}" if unit == 'шт' else f"{daily_rate:.2f}"
            vol_str = f"{int(round(r['Продажи']))}" if unit == 'шт' else f"{r['Продажи']:.2f}"
            print(f"L|{r['Canon_SKU']}|{unit}|{vol_str}|{rate_str}|{r['Охват']}|{ord_str}")

    print("ПРОБЛЕМНЫЕ")
    for _, r in sku_agg.iterrows():
        nm_low = r['Canon_SKU'].lower()
        is_strategic = any(sk in nm_low for sk in STRATEGIC_KIDS)
        if is_strategic:
            continue
        sales_per_store = r['Продажи'] / r['Охват'] if r['Охват'] > 0 else 0
        if r['Охват'] < (total_stores_cnt // 2) and (r['Продажи'] >= 5 or sales_per_store >= 2.0):
            vol_str = f"{int(round(r['Продажи']))}" if r['Ед'] == 'шт' else f"{r['Продажи']:.2f}"
            print(f"P|{r['Canon_SKU']}|{r['Ед']}|{vol_str}|{r['Охват']}|Дыра_в_дистрибуции")
        elif (r['Продажи'] < 14 and r['Охват'] >= (total_stores_cnt // 2)) or \
             ('сыр' in nm_low and 'пряд' in nm_low and r['Продажи'] < 40) or \
             ('детств' in nm_low and r['Продажи'] < 80):
            vol_str = f"{int(round(r['Продажи']))}" if r['Ед'] == 'шт' else f"{r['Продажи']:.2f}"
            print(f"P|{r['Canon_SKU']}|{r['Ед']}|{vol_str}|{r['Охват']}|Неликвид")

    print("МАГАЗИНЫ")
    st_agg = df.groupby('МАГАЗИН').agg(
        Шт=('Количество', lambda x: df.loc[x.index].loc[df.loc[x.index, 'Ед'] == 'шт', 'Количество'].sum()),
        Кг=('Количество', lambda x: df.loc[x.index].loc[df.loc[x.index, 'Ед'] == 'кг', 'Количество'].sum()),
        Всего=('Количество', 'sum')
    ).reset_index().sort_values('Всего', ascending=False)

    net_total_vol = df['Количество'].sum()
    for _, r in st_agg.iterrows():
        share = (r['Всего'] / net_total_vol * 100) if net_total_vol > 0 else 0
        print(f"M|{r['МАГАЗИН']}|{int(round(r['Шт']))}|{r['Кг']:.1f}|{share:.1f}")

    zero_stores = [s for s in all_stores if s not in df['МАГАЗИН'].unique()]
    print("Z|" + (', '.join(zero_stores) if zero_stores else "нет"))

if __name__ == '__main__':
    main()