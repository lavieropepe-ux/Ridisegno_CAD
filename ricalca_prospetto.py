Python
import cv2
import numpy as np
import ezdxf
import argparse

def ricalca_prospetto_in_dxf(image_path, output_dxf, scala=1.0):
    # 1. Carica l'immagine in scala di grigi
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(f"Impossibile trovare l'immagine: {image_path}")

    altezza, larghezza = img.shape

    # 2. Pre-processing: rimuove il rumore di fondo mantenendo i bordi netti
    blur = cv2.bilateralFilter(img, 9, 75, 75)

    # 3. Rilevamento dei bordi (Canny Edge Detection)
    edges = cv2.Canny(blur, threshold1=50, threshold2=150, apertureSize=3)

    # 4. Estrazione delle linee dritte (ideale per prospetti architettonici)
    lines = cv2.HoughLinesP(
        edges,
        rho=1,
        theta=np.pi / 180,
        threshold=50,
        minLineLength=30,
        maxLineGap=10
    )

    # 5. Creazione del file DXF
    doc = ezdxf.new(dxfversion='R2010')
    msp = doc.modelspace()

    if lines is not None:
        for line in lines:
            x1, y1, x2, y2 = line[0]
            # In DXF l'asse Y è invertito rispetto alle immagini OpenCV
            p1 = (x1 * scala, (altezza - y1) * scala)
            p2 = (x2 * scala, (altezza - y2) * scala)
            msp.add_line(p1, p2)

    doc.saveas(output_dxf)
    print(f"Fatto! File salvato in: {output_dxf} ({len(lines) if lines is not None else 0} linee rilevate)")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Converte l'immagine di un prospetto in un file DXF vettoriale.")
    parser.add_argument("input", help="Percorso dell'immagine di input (es. prospetto.jpg)")
    parser.add_argument("output", help="Percorso del file DXF di output (es. prospetto.dxf)")
    parser.add_argument("--scala", type=float, default=1.0, help="Fattore di scala (default: 1.0)")
    args = parser.parse_args()

    ricalca_prospetto_in_dxf(args.input, args.output, args.scala)
