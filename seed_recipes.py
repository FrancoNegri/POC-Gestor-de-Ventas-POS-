import os
import sys

# Asegurar que el script vea la carpeta src
sys.path.append(os.getcwd())

from src.models import init_db, Session, Ingredient, Product, Recipe
from src.services.catalog_service import CatalogService

def clean_value(val):
    if not val or val.strip() == "" or val.strip() == "#N/A" or val.strip() == "#DIV/0!":
        return 0.0
    return float(val.replace(".", "").replace(",", ".").strip())

RAW_RECIPES = """
ingredientes	cantidad	costo	costo final	divisor
harina 0000 x 25kgr	1,02	784	799,68	32,5
manteca pilon 	0,68	9190	6249,2	
polvo hornear	0,02	4000	80	
Pure calabaza	0,42	1584	665,28	
canela	0,01	8400	84	
Chocolate negro semiamargo Alpino x 1kgr	0,3	10000	3000	
azucar blanca x 10kgr	0,9	830	747	
Masa Madre	0,36	711,4	256,104	
galletitas calabaza			365,5773538	
				
ingredientes	cantidad	costo	costo final	divisor
chipa yarará 	1	11000	11000	10
chipa			1100	
				
ingredientes	cantidad	costo	costo final	divisor
harina 0000 x 25kgr	1	784	784	15
grasa bovina x 500gr	0,25	2894	723,5	
queso crema "lezama" x 3kg	0,100	5091,333333	509,1333333	
sal marina x 5kg	0,025	1320	33	
levadura "levina" x 500gr	0,015	5600	84	
bizcochitos			142,2422222	
				
ingredientes	cantidad	costo	costo final	divisor
masa sucre	2	414,2590909	828,5181818	8
masa frola	2	685,9028571	1371,805714	
arenado	2,5	569,0214286	1422,553571	
coco rayado	0,03	3800	114	
Nueces peladas x 1kg	0,05	15600	780	
dulce membrillo	0,7	2292	1604,4	
crumble membrillo			765,1596834	
				
ingredientes	cantidad	costo	costo final	divisor
manteca pilon 	0,15	9190	1378,5	12
azucar blanca x 10kgr	0,08	830	66,4	
azucar negra	0,08	1098	87,84	
huevos	4	200	800	
harina 0000 x 25kgr	0,14	784	109,76	
polvo hornear	0,005	4000	20	
sal marina x 5kg	0,005	1320	6,6	
Chocolate negro semiamargo Alpino x 1kgr	0,45	10000	4500	
cacao en polvo amargo mezcla promedio	0,02	9900	198	
galleta brownie			597,2583333	
				
ingredientes	cantidad	costo	costo final	divisor
manteca pilon 	0,4	9190	3676	32
azucar blanca x 10kgr	0,3	830	249	
maicena	0,6	500	300	
harina 0000 x 25kgr	0,4	784	313,6	
huevos	2	200	400	
limon 	0,15	3500	525	
vainillin 	0,01	432	4,32	
oporto 	0,01	2053,333333	20,53333333	
polvo hornear	0,08	4000	320	
dulce de leche mayol x 10kg	3	2464	7392	
coco rayado	0,2	3800	760	
alfajores			436,2641667	
				
ingredientes	cantidad	costo	costo final	divisor
manteca pilon 	0,25	9190	2297,5	10
azucar blanca x 10kgr	0,44	830	365,2	
harina 0000 x 25kgr	0,35	784	274,4	
huevos	3	200	600	
limon 	0,3	3500	1050	
polvo hornear	0,015	4000	60	
azucar impalpable	0,3	1970	591	
leche	0,22	1150	253	
budin limon rodaja			549,11	
				
ingredientes	cantidad	costo	costo final	divisor
manteca pilon 	0,44	9190	4043,6	29
azucar blanca x 10kgr	0,64	830	531,2	
sal marina x 5kg	0,007	1320	9,24	
harina 0000 x 25kgr	0,96	784	752,64	
cacao en polvo amargo mezcla promedio	0,05	9900	495	
polvo hornear	0,03	4000	120	
huevos	4	200	800	
colorante rojo carmin	0,0075	106666,6667	800	
chocolate blanco Alpino x 1kg	0,25	10000	2500	
queso crema "lezama" x 3kg	0,15	5091,333333	763,7	
azucar impalpable	0,03	1970	59,1	
vainillin 	0,003	432	1,296	
Galleta RV			375,0267586	
				
ingredientes	cantidad	costo	costo final	divisor
manteca pilon 	0,32	9190	2940,8	50
azucar blanca x 10kgr	0,32	830	265,6	
sal marina x 5kg	0,007	1320	9,24	
harina 0000 x 25kgr	0,48	784	376,32	
cacao en polvo amargo mezcla promedio	0,025	9900	247,5	
polvo hornear	0,015	4000	60	
huevos	2	200	400	
colorante rojo carmin	0,0075	106666,6667	800	
chocolate blanco Alpino x 1kg	0,1	10000	1000	
queso crema "lezama" x 3kg	0,23	5091,333333	1171,006667	
azucar impalpable	0,1	1970	197	
Galleta RV mini			149,3493333	
				
ingredientes	cantidad	costo	costo final	divisor
manteca pilon 	0,22	9190	2021,8	13
azucar blanca x 10kgr	0,28	830	232,4	
azucar negra	0,7	1098	768,6	
huevos	2	200	400	
harina 0000 x 25kgr	0,33	784	258,72	
durazno 	0,4	4000	1600	
chocolate blanco Alpino x 1kg	0,15	10000	1500	
naranja 	0,005	2500	12,5	
polvo hornear	0,0012	4000	4,8	
canela	0,01	8400	84	
Galleta Durazno			529,4476923	
				
ingredientes	cantidad	costo	costo final	divisor
harina 0000 x 25kgr	0,14	784	109,76	6
manteca pilon 	0,13	9190	1194,7	
Chocolate negro semiamargo Alpino x 1kgr	0,32	10000	3200	
cacao en polvo amargo mezcla promedio	0,02	9900	198	
oporto 	0,015	2053,333333	30,8	
huevos	4	200	800	
azucar blanca x 10kgr	0,08	830	66,4	
azucar negra	0,08	1098	87,84	
queso crema "lezama" x 3kg	0,3	5091,333333	1527,4	
frutos rojos	0,1	22000	2200	
brownie cheese			1569,15	
				
ingredientes	cantidad	costo	costo final	divisor
harina 0000 x 25kgr	0,14	784	109,76	6
manteca pilon 	0,13	9190	1194,7	
Chocolate negro semiamargo Alpino x 1kgr	0,32	10000	3200	
cacao en polvo amargo mezcla promedio	0,02	9900	198	
oporto 	0,015	2053,333333	30,8	
huevos	4	200	800	
azucar blanca x 10kgr	0,08	830	66,4	
azucar negra	0,08	1098	87,84	
Nueces peladas x 1kg	0,1	15600	1560	
brownie			1207,916667	
				
ingredientes	cantidad	costo	costo final	divisor
harina 0000 x 25kgr	1,2	784	940,8	17
manteca pilon 	0,3	9190	2757	
crema santa maria	0,45	5940	2673	
queso crema "lezama" x 3kg	0,12	5091,333333	610,96	
leche	0,6	1150	690	
azucar blanca x 10kgr	0,18	830	149,4	
huevos	3	200	600	
polvo hornear	0,06	4000	240	
scones dulces			509,48	
				
ingredientes	cantidad	costo	costo final	divisor
manteca pilon 	0,3	9190	2757	10
azucar blanca x 10kgr	0,1	830	83	
dulce de leche mayol x 10kg	0,2	2464	492,8	
harina 0000 x 25kgr	0,3	784	235,2	
huevos	6	200	1200	
polvo hornear	0,015	4000	60	
budin ddl rodaja			482,8	
				
ingredientes	cantidad	costo	costo final	divisor
manteca pilon 	0,3	9190	2757	18
harina 0000 x 25kgr	0,66	784	517,44	
polvo hornear	0,03	4000	120	
sal marina x 5kg	0,012	1320	15,84	
regianito el gauchito	0,15	11190	1678,5	
queso pategras 	0,15	10637	1595,55	
crema santa maria	0,3	5940	1782	
leche	0,3	1150	345	
triangulo de queso			489,5183333	
				
ingredientes	cantidad	costo	costo final	divisor
masa sucre	2,2	414,2590909	911,37	6
arenado	2,5	569,0214286	1422,553571	
manzana verde	1	2000	2000	
crumble manzana porción 			722,3205952	
				
ingredientes	cantidad	costo	costo final	divisor
harina 0000 x 25kgr	1	784	784	21
azucar blanca x 10kgr	0,64	830	531,2	
manteca pilon 	0,44	9190	4043,6	
limon 	0,3	3500	1050	
huevos	4	200	800	
queso crema "lezama" x 3kg	0,3	5091,333333	1527,4	
azucar impalpable	0,06	1970	118,2	
frutos rojos	0,15	22000	3300	
polvo hornear	0,03	4000	120	
Galletas de limon y FR			584,4952381	
				
ingredientes	cantidad	costo	costo final	divisor
manteca pilon 	0,3	9190	2757	25
azucar blanca x 10kgr	0,1	830	83	
miel	0,1	4650	465	
huevos	2	200	400	
harina 0000 x 25kgr	0,5	784	392	
maicena	0,1	500	50	
polvo hornear	0,01	4000	40	
naranja 	0,1	2500	250	
cacao en polvo amargo mezcla promedio	0,03	9900	297	
vainillin 	0,01	432	4,32	
oporto 	0,01	2053,333333	20,53333333	
dulce de leche mayol x 10kg	0,74	2464	1823,36	
chocolate blanco Alpino x 1kg	0,24	10000	2400	
crema santa maria	0,2	5940	1188	
Chocolate negro semiamargo Alpino x 1kgr	0,5	10000	5000	
alfajor de mar			606,8085333	
				
ingredientes	cantidad	costo	costo final	divisor
manteca pilon 	0,4	9190	3676	23
azucar blanca x 10kgr	0,165	830	136,95	
harina 0000 x 25kgr	0,625	784	490	
polvo hornear	0,012	4000	48	
zanahoria	0,33	1000	330	
huevos	4	200	800	
canela	0,005	8400	42	
queso crema "lezama" x 3kg	0,15	5091,333333	763,7	
azucar impalpable	0,03	1970	59,1	
Nueces peladas x 1kg	0,15	15600	2340	
galletas carrot			383,5956522	
				
ingredientes	cantidad	costo	costo final	divisor
manteca pilon 	0,6	9190	5514	32
azucar blanca x 10kgr	0,248	830	205,84	
harina 0000 x 25kgr	0,975	784	764,4	
polvo hornear	0,3	4000	1200	
manzana verde	0,6	2000	1200	
huevos	6	200	1200	
canela	0,01	8400	84	
granola coco y miel	0,3	5038	1511,4	
pasas de uva 	0,11	3900	429	
Nueces peladas x 1kg	0,11	15600	1716	
galletitas manzana			438,4525	
				
ingredientes	cantidad	costo	costo final	divisor
harina 0000 x 25kgr	0,5	784	392	12
manteca pilon 	0,19	9190	1746,1	
azucar blanca x 10kgr	0,12	830	99,6	
leche	0,18	1150	207	
levadura "levina" x 500gr	0,05	5600	280	
Pure calabaza	0,2	1584	316,8	
huevos	1	200	200	
azucar negra	0,12	1098	131,76	
canela	0,005	8400	42	
queso crema "lezama" x 3kg	0,12	5091,333333	610,96	
azucar impalpable	0,06	1970	118,2	
Rollos de canela			345,3683333	
				
ingredientes	cantidad	costo	costo final	divisor
masa sucre	1,5	414,2590909	621,3886364	4
masa frola	1,5	685,9028571	1028,854286	
azucar blanca x 10kgr	0,15	830	124,5	
maicena	0,02	500	10	
Ricota 	0,5	7200	3600	
queso crema "lezama" x 3kg	0,15	5091,333333	763,7	
tarta de ricota			1537,110731	
				
ingredientes	cantidad	costo	costo final	divisor
harina 0000 x 25kgr	0,52	784	407,68	5
azucar blanca x 10kgr	0,4	830	332	
manteca pilon 	0,1	9190	919	
huevos	2	200	400	
polvo hornear	0,015	4000	60	
Chocolate negro semiamargo Alpino x 1kgr	0,2	10000	2000	
leche	0,5	1150	575	
molde budin chico	5	150	750	
budin granizado			1088,736	
				
ingredientes	cantidad	costo	costo final	divisor
Harina 5 * x 25kg	0,5	624	312	2
harina 0000 x 25kgr	0,5	784	392	
manteca pilon 	0,05	9190	459,5	
sal marina x 5kg	0,02	1320	26,4	
Aceite de girasol x 5lt	0,05	1750	87,5	
leche	0,275	1150	316,25	
azucar blanca x 10kgr	0,02	830	16,6	
levadura "levina" x 500gr	0,04	5600	224	
lactal molde			917,125	
				
ingredientes	cantidad	costo	costo final	divisor
Harina integral  x 25kgr	0,66	1422,8	939,048	1,7
Harina 5 * x 25kg	0,36	624	224,64	
sal marina x 5kg	0,024	1320	31,68	
Masa Madre	0,15	711,4	106,71	
mix de semillas	0,08	1714,75	137,18	
agua red	0,765	0,05	0,03825	
int molde			846,6448529	
				
ingredientes	cantidad	costo	costo final	divisor
Harina integral  x 25kgr	0,05	1422,8	71,14	2
Harina 5 * x 25kg	0,8	624	499,2	
sal marina x 5kg	0,02	1320	26,4	
Masa Madre	0,3	711,4	213,42	
levadura seca x 500gr	0,001	7180	7,18	
agua red	0,6	0,05	0,03	
blanco hogaza			408,685	
				
ingredientes	cantidad	costo	costo final	divisor
harina 0000 x 25kgr	1	784	784	24
Aceite de girasol x 5lt	0,200	1750	350	
huevos	4,000	200	800	
agua red	0,800	0,05	0,04	
sal marina x 5kg	0,040	1320	52,8	
levadura "levina" x 500gr	0,024	5600	134,4	
azucar blanca x 10kgr	0,200	830	166	
manteca pilon 	0,720	9190	6616,8	
ajo 	0,5	2000	1000	
pan de ajo			445,335	
				
ingredientes	cantidad	costo	costo final	divisor
harina 0000 x 25kgr	1	784	784	10
huevos	2	200	400	
agua red	0,4	0,05	0,02	
Aceite de girasol x 5lt	0,1	1750	175	
azucar blanca x 10kgr	0,1	830	83	
levadura "levina" x 500gr	0,04	5600	224	
pebete			166,602	
				
ingredientes	cantidad	costo	costo final	divisor
harina 0000 x 25kgr	0,27	784	211,68	2
semolin 	0,03	1032	30,96	
huevos	4	200	800	
sal marina x 5kg	0,05	1320	66	
jamon coc.nat.mont.v	0,35	8100	2835	
queso cremoso "punta de agua"	0,35	6275	2196,25	
sorrentinos de jamon y queso			3069,945	
"""

def seed_recipes():
    session = Session()
    catalog_service = CatalogService(session)
    
    lines = RAW_RECIPES.strip().split("\n")
    current_recipe_items = []
    current_divisor = 1.0
    
    for line in lines:
        parts = line.split("\t")
        if not parts or parts[0].strip() == "" or "ingredientes" in line.lower():
            continue
            
        name = parts[0].strip()
        
        # Si tiene divisor pero no nombre de producto al final, es un item de receta
        # Si no tiene cantidad (parts[1]), es el nombre del producto final que cierra la receta
        qty_str = parts[1].strip() if len(parts) > 1 else ""
        
        if qty_str != "" and qty_str != "0":
            # Es un ingrediente o sub-producto de la receta actual
            qty = clean_value(qty_str)
            divisor_val = clean_value(parts[4]) if len(parts) > 4 else 0
            if divisor_val > 0: current_divisor = divisor_val
            
            # Buscar si es ingrediente o producto
            ing = session.query(Ingredient).filter_by(name=name).first()
            prod = session.query(Product).filter_by(name=name).first()
            
            if ing:
                current_recipe_items.append({"type": "ing", "id": ing.id, "qty": qty})
            elif prod:
                current_recipe_items.append({"type": "prod", "id": prod.id, "qty": qty})
            else:
                print(f"Advertencia: No se encontró '{name}' en la BD.")
        else:
            # Es el producto final
            product_name = name
            p = session.query(Product).filter_by(name=product_name).first()
            if not p:
                # Crear producto si no existe
                p = Product(name=product_name, is_intermediate=False, yield_amount=current_divisor, profit_margin=1.0)
                session.add(p)
                session.flush()
            else:
                # Actualizar divisor
                p.yield_amount = current_divisor
            
            # Guardar items de receta
            # Limpiar receta vieja si existe para evitar duplicados en el seed
            session.query(Recipe).filter_by(product_id=p.id).delete()
            
            for item in current_recipe_items:
                if item["type"] == "ing":
                    catalog_service.add_recipe_item(p.id, item["qty"], ingredient_id=item["id"])
                else:
                    catalog_service.add_recipe_item(p.id, item["qty"], sub_product_id=item["id"])
            
            print(f"Receta cargada: {product_name} (Rendimiento: {current_divisor})")
            
            # Reset para la siguiente receta
            current_recipe_items = []
            current_divisor = 1.0

    session.commit()
    print("¡Recetas populadas con éxito!")

if __name__ == "__main__":
    seed_recipes()
