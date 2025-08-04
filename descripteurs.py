# descripteurs.py
import cv2
import numpy as np
from skimage.feature import graycomatrix, graycoprops, local_binary_pattern
from scipy.spatial import distance

def glcm(chemin_image):
    image = cv2.imread(chemin_image, cv2.IMREAD_GRAYSCALE)
    glcm_matrix = graycomatrix(image, distances=[1], angles=[0], levels=256, symmetric=True, normed=True)
    props = ['contrast', 'dissimilarity', 'homogeneity', 'energy', 'correlation', 'ASM']
    vecteur = [graycoprops(glcm_matrix, p)[0, 0] for p in props]
    return np.array(vecteur)

def lbp_feat(chemin_image):
    image = cv2.imread(chemin_image, cv2.IMREAD_GRAYSCALE)
    radius = 1
    n_points = 8 * radius
    lbp = local_binary_pattern(image, n_points, radius, method="uniform")
    hist, _ = np.histogram(lbp.ravel(), bins=np.arange(0, n_points + 3), range=(0, n_points + 2))
    hist = hist.astype("float")
    hist /= (hist.sum() + 1e-6)
    return hist

def bitdesc_feat(chemin_image):
    image = cv2.imread(chemin_image, cv2.IMREAD_GRAYSCALE)
    image = cv2.resize(image, (64, 64))
    hist = cv2.calcHist([image], [0], None, [64], [0, 256])
    hist = cv2.normalize(hist, hist).flatten()
    return hist

def concat(chemin_image):
    return np.concatenate([glcm(chemin_image), lbp_feat(chemin_image), bitdesc_feat(chemin_image)])

def rechercheImages(signature_base, vecteur_query, distance_type="euclidenne", k=5):
    def dist(v1, v2):
        if distance_type == "manhattan": return distance.cityblock(v1, v2)
        elif distance_type == "chebyshev": return distance.chebyshev(v1, v2)
        elif distance_type == "canberra": return distance.canberra(v1, v2)
        return distance.euclidean(v1, v2)

    scores = [(nom, vec, dist(vecteur_query, vec)) for nom, vec, _ in signature_base if vec is not None]
    scores.sort(key=lambda x: x[2])
    return scores[:k]
