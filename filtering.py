import laspy
import numpy as np
import open3d as o3d
from PyQt5.QtWidgets import QFileDialog

"""
# Перевод из PCD формата в LAS формата
# не используется
def pcd_to_las(pcd):
    hdr = laspy.LasHeader(version="1.2", point_format=0)
    las = laspy.LasData(hdr)

    las.x = np.asarray(pcd.points)[:, 0]
    las.y = np.asarray(pcd.points)[:, 1]
    las.z = np.asarray(pcd.points)[:, 2]

    las.write("output.las")
    print("Successfully converted to output.las")
"""

# Подготовка LasHeader для обработки из las/laz в pcd
def preparing_las(las):
    indices = np.arange(0, len(las.points), 8)

    # координаты по каждому измерению
    my_data_xx = las.x[indices]
    my_data_yy = las.y[indices]
    my_data_zz = las.z[indices]

    hdr = laspy.LasHeader(version="1.2", point_format=0)
    hdr.point_count = len(indices)

    # нахождение отклонения и определение размерности
    hdr.offsets = np.min([my_data_xx, my_data_yy, my_data_zz], axis=1)
    hdr.scales = np.array([0.0001, 0.0001, 0.0001])

    d_las = laspy.LasData(hdr)
    d_las.x = my_data_xx
    d_las.y = my_data_yy
    d_las.z = my_data_zz
    return d_las

# Перевод из LAS формата в PCD формата
# Необходимо для работы с Open3D
def las_to_pcd(las):

    x = las.x - las.header.offsets[0]
    y = las.y - las.header.offsets[1]
    z = las.z - las.header.offsets[2]
    
    points = np.vstack((x, y, z)).transpose()
    points = np.unique(points, axis=0)
    print("points extracted")

    pcd = o3d.geometry.PointCloud()
    pcd.points = o3d.utility.Vector3dVector(points)
    print("points loaded into pcd")
    return pcd

# Радиальная фильтрация
# nb - количество соседних точек
# rad - радиус сферы, центром которого является выбранная точка
def radial_outlier_remover(cl, nb, rad):
    new_cl, ind = cl.remove_radius_outlier(nb_points=nb, radius=rad)
    return new_cl

# Статистической фильтрация
# nb - количество соседних точек
# std - коэффициент отклонения
def statistical_outlier_remover(cl, nb, std):
    new_cl, ind = cl.remove_statistical_outlier(nb_neighbors=nb, std_ratio=(std))
    return new_cl

# Препроцессинг облака точек с воксельным даунсемплингом
def filter_pcd(pcd, nb_stat, nb_radial, std, rad, vox_size):
    cl = statistical_outlier_remover(pcd, nb_stat, std)
    cl = radial_outlier_remover(cl, nb_radial, rad)
    cl = cl.voxel_down_sample(voxel_size=vox_size)
    print("voxing done")
    return cl

def determine_type_file(path):
    if (".laz" in path) or (".las" in path):
        las = laspy.read(path)
        prep_las = preparing_las(las)
        pcd = las_to_pcd(prep_las)
        return pcd
    elif (".pcd" or ".ply") in path:
        pcd = o3d.io.read_point_cloud(path)
        return pcd

def preprocess_file(path, save_path):
    print("reading file")
    file = determine_type_file(path)
    # Характеристики для обработки
    nb_stat = 28
    nb_radial = 12
    std = 0.5
    rad = 0.08
    vox_size = 0.05
    print("filtering pcd")
    cleared_pcd = filter_pcd(file, nb_stat, nb_radial, std, rad, vox_size)
    o3d.io.write_point_cloud(save_path, cleared_pcd)
    print("done")


