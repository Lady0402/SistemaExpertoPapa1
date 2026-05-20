from sistema_experto.motor import diagnosticar

plaga = input("Ingrese la plaga detectada: ")

resultado = diagnosticar(plaga)

print("\nRESULTADO:")
print("Plaga:", resultado["plaga"])
print("Recomendación:", resultado["recomendacion"])