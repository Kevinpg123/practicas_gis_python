import geopandas as gpd

parcelas = gpd.read_file("datos/parcelas.geojson")
ductos = gpd.read_file("datos/ductos.geojson")
pozos = gpd.read_file("datos/pozos.geojson")

# --- 1. Reproyectar (práctica) ---
parcelas_grados = parcelas.to_crs(epsg=4326)
print(parcelas_grados.geometry.head(1))   # ahora las coordenadas son lat/long, tipo -54.2, -25.8

# --- 2. Calcular el área desde la geometría y compararla con la de QGIS ---
parcelas["area_py_ha"] = parcelas.area / 10000
print(parcelas[["propietario", "area_ha", "area_py_ha"]])

# --- 3. Buffer de 200 m alrededor de los ductos, disuelto en una sola zona ---
zona = ductos.copy()
zona["geometry"] = ductos.buffer(200)
zona = zona.dissolve()                      # como "Disolver resultado" en QGIS

# --- 4. ¿Qué pozos están dentro de la zona? (Seleccionar por localización) ---
pozos_en_zona = gpd.sjoin(pozos, zona[["geometry"]], predicate="intersects")
print("Pozos dentro de la zona:")
print(pozos_en_zona[["nombre", "estado"]])

# --- 5. Intersección parcelas ∩ zona ---
afectadas = gpd.overlay(parcelas, zona[["geometry"]], how="intersection")
afectadas["area_afectada_ha"] = afectadas.area / 10000
afectadas["porcentaje"] = afectadas["area_afectada_ha"] * 100 / afectadas["area_py_ha"]

print(afectadas[["propietario", "area_py_ha", "area_afectada_ha", "porcentaje"]].round(2))

# --- 6. Guardar el resultado ---
afectadas.to_file("datos/parcelas_afectadas.geojson", driver="GeoJSON")
print("Resultado guardado")