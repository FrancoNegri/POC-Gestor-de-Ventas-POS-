import os
import sys

# Asegurar que el script vea la carpeta src
sys.path.append(os.getcwd())

from src.models import init_db, Session, Ingredient, Product, Recipe, Sale, Order, Config, Base, engine
from src.services.inventory_service import InventoryService

def clean_value(val):
    if not val or val.strip() == "" or val.strip() == "#DIV/0!":
        return 0.0
    return float(val.replace(".", "").replace(",", ".").strip())

DATA = """
Papelera 60	precio	unidad	costo x unidad	fecha
bandejas de carton N 1	1200	100	12	14/8/24
bandejas de carton N 2	1490	100	14,9	14/8/24
bandejas de carton N 5		1	0	
bandejas de carton redondas N12		1	0	
bandeja de plastico N 105	23,5	1	23,5	7/8/23
budinera papel	150	1	150	5/2/24
bandejas torta dorada N34	340	1	340	18/10/23
bandejas torta dorada N 28	250	1	250	4/10/23
caja chica	110	1	110	
Sobre chico	3900	100	39	19/2/24
sobre medio	1700	100	17	14/8/24
sobre grande	2630	100	26,3	14/8/24
bolsa de corte 20x30	2800	1	2800	23/7/24
rollo de papel madera	11350	1	11350	25/11/23
rollo de film	17700	1	17700	7/10/23
rollo de aluminio	9100	1	9100	11/3
rollo de servilletas	2980	3	993,3333333	7/10
servilletas individuales	4250	1	4250	7/10
vasos cafe N 108	1680	50	33,6	4/9/23
tapa vasos cafe	1050	50	21	4/9/23
caja torta	2000	1	2000	
bandeja madera torta	2500	1	2500	
mangas descartables x10	1450	10	145	4/9/23
ganchitos abrochadora		1	0	
hilo matambrero 	1400	1	1400	24/11/23
folex 20 x 25	4200	1	4200	11/3
bandeja de plastico N 102	575	25	23	26/8/23
sobres madera pequeñitos	800	100	8	25/11
molde flan	130	1	130	17/3
molde pan dulce 500gr	110	1	110	21/11
molde rosca	250	1	250	
bolsita tostis	2750	100	27,5	23/7
caja budinera	32000	32	1000	12/6
molde budin chico	150	1	150	6/2/24
tartera aluminio chica	116	1	116	
frasco almendra	15600	20	780	
frasco amanecer	15600	24	650	
Queseria 64	precio	unidad	costo x unidad	fecha
crema santa maria	14850	2,5	5940	28/10
manteca pilon 	8800	1	9190	28/10/24
queso crema "lezama" x 3kg	15274	3	5091,333333	28/10
queso pategras 	10637	1	10637	21/10
muzzarella "la bonaerense" barra	5500	1	5500	15/4/24
roquefort 	12800	1	12800	21/5/24
Ricota 	3600	0,5	7200	1/9
parmesano 	9000	1	9000	
queso de maquina cayelac	10700	1	10700	15/4/25
lomito ahumado "luvianka"	9959	1	9959	28/10/2024
panceta ahumada	6074	1	6074	19/10
gelatina de frutilla	600	1	600	
vinagre x 5lt	6500	5	1300	
Aceite de girasol x 5lt	8750	5	1750	28/10/24
Aceite de oliva "yancanelo" x 5lt	28200	2	14100	28/10/24
aceitunas	8030	1	8030	10/2/25
grasa bovina x 500gr	2894	1	2894	15/8
levadura "levina" x 500gr	2800	0,5	5600	10/10
tapa de empanadas	2800	15	186,6666667	
spianatta nahuel	10500	1	10500	27/11
tomate triturado  x 950l	1490	1	1490	15/4/24
mortadela "calchaqui"	2561	1	2561	12/9
queso cremoso "punta de agua"	6275	1	6275	14/10
lata de choclo	2700	0,8	3375	6/5/24
mostaza	400	0,25	1600	19/10/23
leche	1150	1	1150	10/10/24
regianito el gauchito	11190	1	11190	1/7/24
jamon coc.nat.mont.v	8100	1	8100	15/4
pasta de avellanas	1004	0,29	3462,068966	11/10
cantimpalo	5565	1	5565	14/11
queso dambo	10655	1	10655	10/6
pastron	13331	1	13331	10/6
miga	7800	10	780	15/4
Cidap	precio	unidad	costo x unidad	fecha
harina 0000 x 25kgr	19600	25	784	15/4
azucar blanca x 10kgr	16600	20	830	1/9/24
azucar negra	1098	1	1098	4/3/24
mix de semillas	6859	4	1714,75	30/4/24
dulce membrillo	11460	5	2292	15/10
semolin 	5160	5	1032	15/10/24
azucar impalpable	1970	1	1970	26/3/24
coco rayado	3800	1	3800	14/11/23
maicena	500	1	500	11/10/23
polvo hornear	12000	3	4000	26/3/24
dulce batata	11900	5	2380	16/12
Molino campodonico	precio	unidad	costo x unidad	fecha
Harina integral  x 25kgr	35570	25	1422,8	15/4
Harina espelta	21550	5	4310	15/4
harina de centeno	62500	20	3125	15/4
Integral Lilen	20900	25	836	15/4
Harina 5 * x 25kg	15600	25	624	15/4
levadura seca x 500gr	3590	0,5	7180	11/12
castañas	9000	1	9000	25/6
Nueces peladas x 1kg	15600	1	15600	15/10
dulce de leche mayol x 10kg	24640	10	2464	01/05/24
granola coco y miel	5038	1	5038	26/2
Dietetica 19 e/67 y plaza	precio	unidad	costo x unidad	fecha
almendras	19500	1	19500	7/4/25
avellanas	18500	1	18500	24/8/23
pasas de uva 	3900	1	3900	11/3
mani pelado 	1500	1	1500	24/8/23
semillas de girasol	1800	1	1800	15/10
semillas de lino	960	1	960	10/10
semillas de sesamo integral	2099	1	2099	10/10
semillas de chia 	2000	1	2000	10/10
avena gruesa	3388	2	1694	10/10
praline 	2900	1	2900	
copos de maiz	4660	1	4660	
canela	8400	1	8400	24/8/23
nuez moscada	769	20	38,45	28/3
condimento de pizza	4900	1	4900	24/8/23
tomates secos	6000	1	6000	7/8/23
gelatina sin sabor	819	0,014	58500	2/4
castañas de caju	16000	1	16000	11/12
arándanos secos	17000	1	17000	
datiles	6050	1	6050	
Cotillon 	precio	unidad	costo x unidad	fecha
colorante rojo carmin	1600	0,015	106666,6667	11/3
grana de colores	380	0,05	7600	18/9/23
vainillin 	2160	5	432	18/10/23
nutella	6253	0,35	17865,71429	7/4
Dietetica mayorista 30 e/36 y 37	precio	unidad	costo x unidad	fecha
Chocolate negro semiamargo Alpino x 1kgr	5000	0,5	10000	7/4
chocolate blanco Alpino x 1kg	5000	0,5	10000	7/4
sal marina x 5kg	6600	5	1320	15/10/24
sal gruesa	2000	1	2000	
mantequilla de mani	4500	0,485	9278,350515	
fruta 	precio	unidad	costo x unidad	fecha
manzana verde	2000	1	2000	7/4
limon 	3500	1	3500	28/10
naranja 	2500	1	2500	28/10
mandarina 	1500	1	1500	15/10/24
arandanos	2000	0,125	16000	14/11/25
banana	2800	1	2800	13/8/24
maracuya 	20000	1	20000	
frutilla	2000	1	2000	28/10
durazno 	4000	1	4000	28/10/24
ciruela	3500	1	3500	2/4
miel	4650	1	4650	10/10/24
frutos rojos	22000	1	22000	24/9/24
huevos	6000	30	200	15/10/25
pera	2000	1	2000	2/4
membrillo	1000	1	1000	
cereza	2000	1	2000	
verdura	precio	unidad	costo x unidad	fecha
cabutia	1000	1	1000	13/10/24
zanahoria	1000	1	1000	7/11/24
papa	990	1	990	6/5/24
ajo 	2000	1	2000	10/10/24
cebolla blanca	700	1	700	28/10/24
cebolla morada	1300	1	1300	21/5
cebolla de verdeo	2000	1	2000	21/5
tomate perita	3000	1	3000	13/8/24
tomate cherry	3500	1	3500	28/10
morron	2500	1	2500	28/10/24
Brocoli	1500	1	1500	16/9/24
berenjena	3000	1	3000	28/10/24
espinaca	700	1	700	28/10/24
lechuga	850	1	850	27/11/23
rucula	250	1	250	17/8/23
champignones	9000	1	9000	15/10
repollo morado	2000	1	2000	
palta	1500	1	1500	10/10/24
pepino 	400	1	400	20/8/23
ajies vinagre	800	1	800	20/8/23
zapallito zukini	2000	1	2000	15/1/24
albahaca	1000	1	1000	28/10
almacen 	precio	unidad	costo x unidad	fecha
oporto 	1540	0,75	2053,333333	19/9/23
cafe	12000	0,5	24000	8/8/24
agua red	0,05	1	0,05	
galletita lincoln	780	1	780	
Otros/sub-recetas	precio	unidad	costo x unidad	fecha
Masa Madre			711,4	
Masa tartas			122,482398	
Pure calabaza			1584	
pionono basico			1579,68	
bizcochuelo basico			1398	
crema de limon			4547	
crema pastelera			1836,25	
crema pastelera chocolate			2836,25	
masa sucre			414,2590909	
masa frola			685,9028571	
lactal de molde			917,125	
ciabatta			290,0808333	
sabayo de cafe 			3048,373333	
trenza chica			383,905	
arenado			569,0214286	
galletitas de agua	900	1	900	
baño de chocolate			3526,25	
crema bariloche			4179,36	
crema caramelo 			959,775	
pebete			166,602	
chipa yarará 	11000	1	11000	
ganache de dulce de leche		1	4179,36	
crema de manteca			3460,416667	
crema mascarpone			2184,583333	
pollo	7000	1	7000	
salame	5000	0,25	20000	
tapa de nalga	7000	1	7000	
carne picada	6500	1	6500	
focaccia 			1121,590625
"""

def seed():
    init_db()
    session = Session()
    service = InventoryService(session)
    
    # Limpiar tablas para un inicio fresco
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    
    current_category = ""
    current_location = ""
    
    lines = DATA.strip().split("\n")
    for line in lines:
        parts = line.split("\t")
        if not parts or parts[0].strip() == "": continue
        
        # Detectar cabeceras de sección
        if "precio" in line.lower() and "unidad" in line.lower():
            header = parts[0].strip()
            if "Otros/sub-recetas" in header:
                current_category = "Sub-Recetas"
                current_location = "Interno"
            else:
                current_location = header
                # Intentar deducir categoría
                if "fruta" in header.lower(): current_category = "Frutas"
                elif "verdura" in header.lower(): current_category = "Verduras"
                elif "papelera" in header.lower(): current_category = "Packaging"
                elif "queseria" in header.lower(): current_category = "Lácteos"
                else: current_category = "Materia Prima"
            continue

        name = parts[0].strip()
        
        # Manejar Sub-Recetas como Productos
        if current_category == "Sub-Recetas":
            cost_idx = 3 if len(parts) > 3 else 1
            cost = clean_value(parts[cost_idx])
            if cost > 0:
                p = Product(name=name, is_intermediate=True, profit_margin=0.0, yield_amount=1.0)
                session.add(p)
            continue

        # Manejar Ingredientes
        price = clean_value(parts[1]) if len(parts) > 1 else 0.0
        unit_qty = clean_value(parts[2]) if len(parts) > 2 else 1.0
        
        if unit_qty == 0: unit_qty = 1.0
        
        # Deducir unidad de medida del nombre o contexto
        unit_name = "unid."
        lname = name.lower()
        if " kg" in lname or "kgr" in lname or "5lt" in lname: unit_name = "kg/lt"
        elif "gr" in lname or "ml" in lname: unit_name = "gr/ml"
        
        try:
            service.create_ingredient(
                name=name,
                unit=unit_name,
                total_price=price if price > 0 else clean_value(parts[3]) if len(parts)>3 else 0,
                total_qty=unit_qty if price > 0 else 1.0,
                category=current_category,
                location=current_location
            )
            print(f"Cargado: {name}")
        except Exception as e:
            print(f"Error cargando {name}: {e}")
            session.rollback()

    session.commit()
    print("¡Base de Datos populada con éxito!")

if __name__ == "__main__":
    seed()
