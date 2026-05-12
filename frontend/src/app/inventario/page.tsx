'use client';

import { useState, useEffect } from 'react';
import Layout from '@/components/Layout';
import api from '@/lib/api';
import toast from 'react-hot-toast';
import { HiPlus, HiSearch, HiPencil, HiTrash, HiExclamation } from 'react-icons/hi';
import Button from '@/components/ui/Button';
import Input from '@/components/ui/Input';
import Select from '@/components/ui/Select';
import Modal from '@/components/ui/Modal';
import Table from '@/components/ui/Table';
import Badge from '@/components/ui/Badge';
import ConfirmDialog from '@/components/ui/ConfirmDialog';

interface Producto {
  id: number;
  codigo: string;
  nombre: string;
  descripcion: string;
  categoria: number;
  categoria_nombre: string;
  stock_actual: number;
  stock_minimo: number;
  unidad: string;
  unidad_display: string;
  perecible: boolean;
  precio_compra: number;
  precio_venta: number;
  stock_bajo: boolean;
  activo: boolean;
}

interface Categoria {
  id: number;
  nombre: string;
  tipo: string;
}

export default function InventarioPage() {
  const [productos, setProductos] = useState<Producto[]>([]);
  const [categorias, setCategorias] = useState<Categoria[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);
  const [totalCount, setTotalCount] = useState(0);
  const [showModal, setShowModal] = useState(false);
  const [showDelete, setShowDelete] = useState(false);
  const [selected, setSelected] = useState<Producto | null>(null);
  const [isSaving, setIsSaving] = useState(false);

  const [form, setForm] = useState({
    codigo: '', nombre: '', descripcion: '', categoria: '',
    stock_actual: '0', stock_minimo: '0', unidad: 'unidad',
    perecible: false, precio_compra: '0', precio_venta: '0',
  });

  useEffect(() => {
    fetchProductos();
    fetchCategorias();
  }, [search, page]);

  const fetchProductos = async () => {
    try {
      const params: any = { page };
      if (search) params.search = search;
      const response = await api.get('/productos/', { params });
      setProductos(response.data.results || response.data);
      setTotalCount(response.data.count || (response.data.results || response.data).length);
    } catch (error) {
      toast.error('Error al cargar productos');
    } finally {
      setIsLoading(false);
    }
  };

  const fetchCategorias = async () => {
    try {
      const response = await api.get('/categorias/');
      setCategorias(response.data.results || response.data);
    } catch (error) {}
  };

  const openCreate = () => {
    setSelected(null);
    setForm({ codigo: '', nombre: '', descripcion: '', categoria: '', stock_actual: '0', stock_minimo: '0', unidad: 'unidad', perecible: false, precio_compra: '0', precio_venta: '0' });
    setShowModal(true);
  };

  const openEdit = (p: Producto) => {
    setSelected(p);
    setForm({
      codigo: p.codigo, nombre: p.nombre, descripcion: p.descripcion || '',
      categoria: String(p.categoria), stock_actual: String(p.stock_actual),
      stock_minimo: String(p.stock_minimo), unidad: p.unidad,
      perecible: p.perecible, precio_compra: String(p.precio_compra),
      precio_venta: String(p.precio_venta),
    });
    setShowModal(true);
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSaving(true);
    const payload = { ...form, categoria: Number(form.categoria), stock_actual: Number(form.stock_actual), stock_minimo: Number(form.stock_minimo), precio_compra: Number(form.precio_compra), precio_venta: Number(form.precio_venta) };

    try {
      if (selected) {
        await api.put(`/productos/${selected.id}/`, payload);
        toast.success('Producto actualizado');
      } else {
        await api.post('/productos/', payload);
        toast.success('Producto creado');
      }
      setShowModal(false);
      fetchProductos();
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Error al guardar');
    } finally {
      setIsSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!selected) return;
    try {
      await api.delete(`/productos/${selected.id}/`);
      toast.success('Producto eliminado');
      setShowDelete(false);
      fetchProductos();
    } catch (error) {
      toast.error('Error al eliminar');
    }
  };

  const columns = [
    { key: 'codigo', label: 'Codigo', render: (val: string) => <span className="font-mono text-xs">{val}</span> },
    { key: 'nombre', label: 'Nombre', render: (val: string) => <span className="font-medium">{val}</span> },
    { key: 'categoria_nombre', label: 'Categoria' },
    { key: 'stock_actual', label: 'Stock', render: (val: number, row: Producto) => (
      <div className="flex items-center gap-2">
        <span className={row.stock_bajo ? 'text-red-600 font-semibold' : 'text-gray-900'}>
          {parseFloat(String(val)).toFixed(0)} {row.unidad_display}
        </span>
        {row.stock_bajo && <HiExclamation className="w-4 h-4 text-red-500" />}
      </div>
    )},
    { key: 'precio_venta', label: 'Precio', render: (val: number) => `S/ ${parseFloat(String(val)).toFixed(2)}` },
    { key: 'activo', label: 'Estado', render: (val: boolean) => (
      <Badge variant={val ? 'success' : 'default'}>{val ? 'Activo' : 'Inactivo'}</Badge>
    )},
    { key: 'actions', label: '', render: (_: any, row: Producto) => (
      <div className="flex items-center gap-1">
        <button onClick={(e) => { e.stopPropagation(); openEdit(row); }} className="p-1.5 rounded hover:bg-gray-100">
          <HiPencil className="w-4 h-4 text-gray-500" />
        </button>
        <button onClick={(e) => { e.stopPropagation(); setSelected(row); setShowDelete(true); }} className="p-1.5 rounded hover:bg-red-50">
          <HiTrash className="w-4 h-4 text-red-500" />
        </button>
      </div>
    )},
  ];

  const unidadOptions = [
    { value: 'unidad', label: 'Unidad' },
    { value: 'docena', label: 'Docena' },
    { value: 'metro', label: 'Metro' },
    { value: 'kilogramo', label: 'Kilogramo' },
    { value: 'paquete', label: 'Paquete' },
  ];

  return (
    <Layout>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Inventario</h1>
            <p className="text-sm text-gray-500 mt-1">Productos y control de stock</p>
          </div>
          <Button onClick={openCreate} icon={<HiPlus className="w-4 h-4" />}>Nuevo Producto</Button>
        </div>

        <div className="relative max-w-sm">
          <HiSearch className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
          <input type="text" placeholder="Buscar producto..." value={search} onChange={(e) => setSearch(e.target.value)} className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-pink-500" />
        </div>

        <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
          <Table columns={columns} data={productos} isLoading={isLoading} emptyMessage="No hay productos" totalCount={totalCount} page={page} onPageChange={setPage} />
        </div>
      </div>

      <Modal isOpen={showModal} onClose={() => setShowModal(false)} title={selected ? 'Editar Producto' : 'Nuevo Producto'} size="lg">
        <form onSubmit={handleSave} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <Input label="Codigo *" required value={form.codigo} onChange={(e) => setForm({ ...form, codigo: e.target.value })} />
            <Input label="Nombre *" required value={form.nombre} onChange={(e) => setForm({ ...form, nombre: e.target.value })} />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <Select label="Categoria *" required options={categorias.map(c => ({ value: c.id, label: c.nombre }))} value={form.categoria} onChange={(e) => setForm({ ...form, categoria: e.target.value })} placeholder="Seleccionar..." />
            <Select label="Unidad *" options={unidadOptions} value={form.unidad} onChange={(e) => setForm({ ...form, unidad: e.target.value })} />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <Input label="Stock Actual" type="number" value={form.stock_actual} onChange={(e) => setForm({ ...form, stock_actual: e.target.value })} />
            <Input label="Stock Minimo" type="number" value={form.stock_minimo} onChange={(e) => setForm({ ...form, stock_minimo: e.target.value })} />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <Input label="Precio Compra" type="number" step="0.01" value={form.precio_compra} onChange={(e) => setForm({ ...form, precio_compra: e.target.value })} />
            <Input label="Precio Venta" type="number" step="0.01" value={form.precio_venta} onChange={(e) => setForm({ ...form, precio_venta: e.target.value })} />
          </div>
          <div className="flex items-center gap-2">
            <input type="checkbox" id="perecible" checked={form.perecible} onChange={(e) => setForm({ ...form, perecible: e.target.checked })} className="rounded border-gray-300 text-pink-600 focus:ring-pink-500" />
            <label htmlFor="perecible" className="text-sm text-gray-700">Producto perecible</label>
          </div>
          <div className="flex gap-3 pt-2">
            <Button variant="secondary" type="button" onClick={() => setShowModal(false)} className="flex-1">Cancelar</Button>
            <Button type="submit" isLoading={isSaving} className="flex-1">{selected ? 'Actualizar' : 'Crear'}</Button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog isOpen={showDelete} onClose={() => setShowDelete(false)} onConfirm={handleDelete} title="Eliminar Producto" message={`Eliminar ${selected?.nombre}?`} confirmText="Eliminar" />
    </Layout>
  );
}
