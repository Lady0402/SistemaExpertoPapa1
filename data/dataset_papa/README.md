# Dataset para CNN — Enfermedades de papa

Coloca fotos en subcarpetas (una por enfermedad):

```
dataset_papa/
  tizon_tardio/
  sarna_fungosa/
  gusano_blanco/
  marchites_verticilum/
  polilla_papa/
  pudricion_seca/
  sano/
```

Entrenar:

```bash
cd backend
python entrenar_cnn.py --dataset ../data/dataset_papa --epochs 20
```

El modelo se guarda en `backend/sistema_experto/cnn_plagas.pt`.
