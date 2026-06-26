with open('D:/proyecto_contador/datos_csi.csv', 'r') as f:
    lines = f.readlines()

print(f'Total lineas: {len(lines)}')
print('Primera linea CSI:')
for line in lines:
    if 'CSI_DATA' in line:
        print(line[:150])
        break