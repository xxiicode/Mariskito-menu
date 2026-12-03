"""Generate the public catalog from the Google Sheets master export.
Only confirmed customer-facing fields are included in the output.
Usage: python tools/build_menu.py master.xlsx
"""
import json, sys, re, unicodedata
from pathlib import Path
from openpyxl import load_workbook

groups = [
 ('Pescados y mariscos','seafood','Fish & seafood'),
 ('Entradas','entradas','Starters'),
 ('Recomendaciones','recomendaciones','House favourites'),
 ('Pastas','pastas','Pasta'),
 ('Picadas','picadas','Sharing platters'),
 ('Pollo','pollo','Chicken'),
 ('Veggie','veggie','Vegetarian'),
 ('Ensaladas','ensaladas','Salads'),
 ('Hamburguesas de pescado','hamburguesas-pescado','Fish burgers'),
 ('Hamburguesas de pollo','hamburguesas-pollo','Chicken burgers'),
 ('Hamburguesas de carne','hamburguesas-carne','Beef burgers'),
 ('Sándwich de lomito','lomito','Steak sandwiches'),
 ('Sándwich de milanesa de ternera','milanesa','Breaded beef sandwiches'),
 ('Sándwich de pescado','sandwich-pescado','Fish sandwich'),
 ('Tostados','tostados','Toasted sandwiches'),
 ('Panchos','panchos','Hot dogs'),
 ('Bebidas','bebidas','Drinks'),
 ('Tragos','tragos','Cocktails & mixed drinks'),
]
english = """Fried calamari
Fried small silversides
Marinated prawns
Prawns with garlic and parsley
Prawns in white wine
Hake fish fingers
Chicken nuggets
—
French fries
Fries with garlic and parsley
Fried egg
—
—
Potato omelette
Summer squash omelette
Caprese omelette
Vegan scramble
Lettuce and tomato
Mixed salad (lettuce, tomato and onion)
House salad (five seasonal ingredients)
Grilled salmon with boiled potato
Griddled pollock with boiled potato
Pan-fried pollock with boiled potato
Napolitana-style hake fillet with mash
Napolitana-style sea bass fillet with mash
Napolitana-style sole fillet with mash
Fried silverside
Pickled silverside
Seafood stew
Classic (lettuce and tomato or ham and cheese)
Loaded (lettuce, tomato, ham and cheese)
Special (lettuce, tomato, ham, cheese and egg)
Classic (lettuce and tomato or ham and cheese)
Loaded (lettuce, tomato, ham and cheese)
Special (lettuce, tomato, ham, cheese and egg)
Classic (lettuce and tomato or ham and cheese)
Loaded (lettuce, tomato, ham and cheese)
Special (lettuce, tomato, ham, cheese and egg)
Classic (lettuce and tomato or ham and cheese)
Loaded (lettuce, tomato, ham and cheese)
Special (lettuce, tomato, ham, cheese and egg)
Classic (lettuce and tomato or ham and cheese)
Loaded (lettuce, tomato, ham and cheese)
Special (lettuce, tomato, ham, cheese and egg)
Ham and cheese with a fried egg
Ham, cheese, fried egg and griddled onion
Tomato, cheese and egg
—
Mixed platter for two
Mixed platter for four
Hot dog with condiments
Hot dog with ham and cheese
Hot dog with sauerkraut
Large hot dog with condiments
Large hot dog with ham and cheese
Large hot dog with sauerkraut
Swiss-style chicken breast
Grilled chicken breast with leek sauce
Soft drink 500 ml
Soft drink 1.5 L
Flavoured water 500 ml
Flavoured water 1.5 L
Still water 1.5 L
Sparkling water 500 ml
House wine
Draught beer
Small bottle of craft beer
Beer 473 ml
Stella or Corona 473 ml
Regular beer 710 ml
Fernet
Gancia
Daiquiri
Lemonade
—
Gin and tonic
—
—
Mojito
Rotisserie chicken
Empanadas (beef, beef and raisins, chicken, ham and cheese, or fish)
Breaded cutlet topped with a fried egg
Ravioli
Tagliatelle
Gnocchi
Bolognese
Tomato sauce
Chicken stew sauce
Prawn and squid sauce
Stella or Heineken 710 ml""".splitlines()
assert len(english)==90
meta = {name:(target,en) for name,target,en in groups}
by_group = {name:[] for name,_,_ in groups}
sauces=[]
seen=set()
def slug(value):
 return re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFKD',value).encode('ascii','ignore').decode().lower()).strip('-')
def build(records):
 for row in records:
  if not any(row):continue
  key,cat,name,price,status,*rest=(list(row)+[None]*5)[:8]
  if not isinstance(key,str) or not re.fullmatch(r'M[0-9]{3,}',key) or key in seen: raise ValueError(f'ID ausente, inválido o duplicado: {key}')
  seen.add(key)
  if status!='Confirmado':continue
  if not isinstance(name,str) or not name.strip() or not isinstance(cat,str) or not cat.strip():
   raise ValueError(f'Falta nombre/categoría en {key}')
  if type(price) not in (int,float) or price%1 or price<0 or (price==0 and cat!='Salsas'):
   raise ValueError(f'Precio no válido para {key}: {price}')
  idx=int(key[1:]);translated=english[idx-1] if 1<=idx<=len(english) else name
  if translated=='—':translated=name
  product=dict(name=name,en=translated,price=int(price))
  if cat=='Salsas':sauces.append(product)
  else:by_group.setdefault(cat,[]).append(product)
 result=[]
 for name,items in by_group.items():
  if not items:continue
  target,en=meta.get(name,(slug(name),name))
  result.append(dict(id=target,name=name,en=en,items=items))
 return dict(groups=result,sauces=sauces)
if __name__=='__main__':
 path=Path(sys.argv[1])
 if path.suffix=='.json':
  rows=json.loads(path.read_text())
 else:
  rows=list(load_workbook(path,data_only=True,read_only=True)['Registro'].values)
 assert rows[0][:5]==['ID','Categoría','Producto / variante','Precio ARS','Estado'] or list(rows[0][:5])==['ID','Categoría','Producto / variante','Precio ARS','Estado']
 content=build(rows[1:]); out=Path(__file__).resolve().parents[1]/'dist'/'menu-data.js'
 out.write_text('window.MARISKITO_MENU = '+json.dumps(content,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
 print(f"{sum(len(g['items']) for g in content['groups'])} productos, {len(content['sauces'])} salsas")
