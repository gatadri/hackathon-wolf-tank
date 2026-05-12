'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import Layout from '@/components/Layout';
import api from '@/lib/api';
import toast from 'react-hot-toast';
import { HiPlus, HiSearch, HiPencil, HiTrash, HiStar, HiLightningBolt, HiEye } from 'react-icons/hi';
import Button from '@/components/ui/Button';
import Input from '@/components/ui/Input';
import Modal from '@/components/ui/Modal';
import Table from '@/components/ui/Table';
import Badge from '@/components/ui/Badge';
import ConfirmDialog from '@/components/ui/ConfirmDialog';

export default function ClientesPage() {
  const router = useRouter();
  const [clientes, setClientes] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [filtroTipo, setFiltroTipo] = useState('');
  const [page, setPage] = useState(1);
  const [totalCount, setTotalCount] = useState(0);
  const [showModal, setShowModal] = useState(false);
  const [showQuickModal, setShowQuickModal] = useState(false);
  const [showDelete, setShowDelete] = useState(false);
  const [selected, setSelected] = useState<any>(null);
  const [isSaving, setIsSaving] = useState(false);

  const [form, setForm] = useState({ nombre: '', telefono: '', email: '', direccion: '', notas: '' });
  const [quickForm, setQuickForm] = useState({ nombre: '', telefono: '' });

  useEffect(() => { fetchClientes(); }, [search, filtroTipo, page]);

  const fetchClientes = async () => {
    try {
      const params: any = { page };
      if (search) params.search = search;
      if (filtroTipo) params.tipo = filtroTipo;
      const response = await api.get('/clientes/', { params });
      setClientes(response.data.results || response.data);
      setTotalCount(response.data.count || (response.data.results || response.data).length);
    } catch (error) { toast.error('Error al cargar clientes'); }
    finally { setIsLoading(false); }
  };

  const openCreate = () => {
    setSelected(null);
    setForm({ nombre: '', telefono: '', email: '', direccion: '', notas: '' });
    setShowModal(true);
  };

  const openEdit = (c: any) => {
    setSelected(c);
    setForm({ nombre: c.nombre, telefono: c.telefono, email: c.email || '', direccion: c.direccion || '', notas: c.notas || '' });
    setShowModal(true);
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSaving(true);
    try {
      if (selected) { await api.put(`/clientes/${selected.id}/`, form); toast.success('Cliente actualizado'); }
      else { await api.post('/clientes/', form); toast.success('Cliente creado'); }
      setShowModal(false); fetchClientes();
    } catch (error) { toast.error('Error al guardar'); }
    finally { setIsSaving(false); }
  };

  const handleQuickSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSaving(true);
    try {
      await api.post('/clientes/registro_rapido/', quickForm);
      toast.success('Cliente registrado');
      setShowQuickModal(false);
      setQuickForm({ nombre: '', telefono: '' });
      fetchClientes();
    } catch (error) { toast.error('Error al registrar'); }
    finally { setIsSaving(false); }
  };

  const handleDelete = async () => {
    if (!selected) return;
    try { await api.delete(`/clientes/${selected.id}/`); toast.success('Cliente eliminado'); setShowDelete(false); fetchClientes(); }
    catch (error) { toast.error('Error al eliminar'); }
  };

  const columns = [
    { key: 'nombre', label: 'Nombre', render: (val: string, row: any) => (
      <div className="flex items-center gap-2">
        <span className="font-medium">{val}</span>
        {row.es_vip && <HiStar className="w-4 h-4 text-yellow-500" />}
      </div>
    )},
    { key: 'telefono', label: 'Telefono' },
    { key: 'email', label: 'Email', render: (val: string) => val || '-' },
    { key: 'total_compras', label: 'Compras', render: (val: number) => <Badge variant={val > 5 ? 'success' : 'default'}>{val}</Badge> },
    { key: 'total_gastado', label: 'Gastado', render: (val: number) => `S/ ${parseFloat(String(val || 0)).toFixed(2)}` },
    { key: 'actions', label: '', render: (_: any, row: any) => (
      <div className="flex gap-1">
        <button onClick={(e) => { e.stopPropagation(); router.push(`/clientes/${row.id}`); }} className="p-1.5 rounded hover:bg-gray-100" title="Ver perfil"><HiEye className="w-4 h-4 text-blue-500" /></button>
        <button onClick={(e) => { e.stopPropagation(); openEdit(row); }} className="p-1.5 rounded hover:bg-gray-100"><HiPencil className="w-4 h-4 text-gray-500" /></button>
        <button onClick={(e) => { e.stopPropagation(); setSelected(row); setShowDelete(true); }} className="p-1.5 rounded hover:bg-red-50"><HiTrash className="w-4 h-4 text-red-500" /></button>
      </div>
    )},
  ];

  return (
    <Layout>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Clientes</h1>
            <p className="text-sm text-gray-500 mt-1">Gestion de clientes y CRM</p>
          </div>
          <div className="flex gap-2">
            <Button variant="secondary" onClick={() => setShowQuickModal(true)} icon={<HiLightningBolt className="w-4 h-4" />}>Registro Rapido</Button>
            <Button onClick={openCreate} icon={<HiPlus className="w-4 h-4" />}>Nuevo Cliente</Button>
          </div>
        </div>

        {/* Filtros */}
        <div className="flex gap-3 items-center flex-wrap">
          <div className="relative flex-1 max-w-sm">
            <HiSearch className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
            <input type="text" placeholder="Buscar por nombre, telefono o email..." value={search} onChange={(e) => setSearch(e.target.value)} className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-pink-500" />
          </div>
          <div className="flex gap-2">
            {[
              { k: '', l: 'Todos' },
              { k: 'frecuentes', l: 'Frecuentes' },
              { k: 'vip', l: 'VIP' },
              { k: 'inactivos', l: 'Inactivos' },
            ].map(f => (
              <button key={f.k} onClick={() => setFiltroTipo(f.k)} className={`px-3 py-1.5 text-sm rounded-lg font-medium transition ${filtroTipo === f.k ? 'bg-pink-100 text-pink-700' : 'bg-white text-gray-600 border border-gray-200 hover:bg-gray-50'}`}>
                {f.l}
              </button>
            ))}
          </div>
        </div>

        {/* Tabla */}
        <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
          <Table columns={columns} data={clientes} isLoading={isLoading} emptyMessage="No hay clientes" totalCount={totalCount} page={page} onPageChange={setPage} />
        </div>
      </div>

      {/* Modal completo */}
      <Modal isOpen={showModal} onClose={() => setShowModal(false)} title={selected ? 'Editar Cliente' : 'Nuevo Cliente'}>
        <form onSubmit={handleSave} className="space-y-4">
          <Input label="Nombre *" required value={form.nombre} onChange={(e) => setForm({ ...form, nombre: e.target.value })} />
          <Input label="Telefono *" required value={form.telefono} onChange={(e) => setForm({ ...form, telefono: e.target.value })} />
          <Input label="Email" type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          <Input label="Direccion" value={form.direccion} onChange={(e) => setForm({ ...form, direccion: e.target.value })} />
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Notas</label>
            <textarea value={form.notas} onChange={(e) => setForm({ ...form, notas: e.target.value })} rows={3} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-pink-500" />
          </div>
          <div className="flex gap-3 pt-2">
            <Button variant="secondary" type="button" onClick={() => setShowModal(false)} className="flex-1">Cancelar</Button>
            <Button type="submit" isLoading={isSaving} className="flex-1">{selected ? 'Actualizar' : 'Crear'}</Button>
          </div>
        </form>
      </Modal>

      {/* Modal rapido */}
      <Modal isOpen={showQuickModal} onClose={() => setShowQuickModal(false)} title="Registro Rapido" size="sm">
        <form onSubmit={handleQuickSave} className="space-y-4">
          <Input label="Nombre *" required value={quickForm.nombre} onChange={(e) => setQuickForm({ ...quickForm, nombre: e.target.value })} />
          <Input label="Telefono *" required value={quickForm.telefono} onChange={(e) => setQuickForm({ ...quickForm, telefono: e.target.value })} />
          <div className="flex gap-3 pt-2">
            <Button variant="secondary" type="button" onClick={() => setShowQuickModal(false)} className="flex-1">Cancelar</Button>
            <Button type="submit" isLoading={isSaving} className="flex-1">Registrar</Button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog isOpen={showDelete} onClose={() => setShowDelete(false)} onConfirm={handleDelete} title="Eliminar Cliente" message={`Eliminar a ${selected?.nombre}?`} confirmText="Eliminar" />
    </Layout>
  );
}
