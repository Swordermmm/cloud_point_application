# -*- coding: utf-8 -*-
import pyvista as pv
import open3d as o3d


def import_pcd(path):
    pcd = pv.read(path)
    return pcd

def edit_pcd(path):
    pcd = o3d.io.read_point_cloud(path)
    o3d.visualization.draw_geometries_with_editing([pcd])
    
def save_pcd(path, file):
    pcd = o3d.io.read_point_cloud(file)
    o3d.io.write_point_cloud(path, pcd)