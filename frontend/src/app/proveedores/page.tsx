'use client';

import { useState, useEffect } from 'react';
import Layout from '@/components/Layout';
import api from '@/lib/api';
import toast from 'react-hot-toast';
import { HiPlus, HiPencil, HiTrash } from 'react-icons/hi';
import Button from '@/components/ui/Button';
import Input from '@/components/ui/Input';
import Modal from '@/components/ui/Modal';
import Table from '@/components/ui/Table';
import ConfirmDialog from '@/components/ui/ConfirmDialog';

export default function ProveedoresPage() {
  const [proveedores, setProveedores] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [showDelete, setShowDelete] = useState(false);
  const [selected, setSelected] = useState<any>(null);
  const [isSaving, setIsSaving] = useState(false);

  const [form, setForm] = useState({ nombre: '', telefono: '', email: '', direccion: '', contacto: '', notas: '' });

  useEffect(() => { fetchProveedores(); }, []);

  const fetchProveedores = async () => {
    try {
      const response = await api.get('/proveedores/');
      setProveedores(response.data.results || response.data);
    } catch (error) { toast.error('Error al cargar proveedores'); }
    finally { setIsLoading(false); }
  };

  const openCreate = () => { setSelected(null); setForm({ nombre: '', telefono: '', email: '', direccion: '', contacto: '', notas: '' }); setShowModal(true); };

  const openEdit = (p: any) => {
    setSelected(p);
    setForm({ nombre: p.nombre, telefono: p.telefono, email: p.email || '', direccion: p.direccion || '', contacto: p.contacto || '', notas: p.notas || '' });
    setShowModal(true);
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSaving(true);
    try {
      if (selected) { await api.put(`/proveedores/${selected.id}/`, form); toast.success('Proveedor actualizado'); }
      else { await api.post('/proveedores/', form); toast.success('Proveedor creado'); }
      setShowModal(false); fetchProveedores();
    } catch (error) { toast.error('Error al guardar'); }
    finally { setIsSaving(false); }
  };

  const handleDelete = async () => {
    if (!selected) return;
    try { await api.delete(`/proveedores/${selected.id}/`); toast.success('Proveedor eliminado'); setShowDelete(false); fetchProveedores(); }
    catch (error) { toast.error('Error al eliminar'); }
  };

  const columns = [
    { key: 'nombre', label: 'Nombre', render: (val: string) => <span className="font-medium">{val}</span> },
    { key: 'telefono', label: 'Telefono' },
    { key: 'email', label: 'Email', render: (val: string) => val || '-' },
    { key: 'contacto', label: 'Contacto', render: (val: string) => val || '-' },
    { key: 'actions', label: '', render: (_: any, row: any) => (
      <div className="flex gap-1">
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
            <h1 className="text-2xl font-bold text-gray-900">Proveedores</h1>
            <p className="text-sm text-gray-500 mt-1">Gestion de proveedores y compras</p>
          </div>
          <Button onClick={openCreate} icon={<HiPlus className="w-4 h-4" />}>Nuevo Proveedor</Button>
        </div>
        <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
          <Table columns={columns} data={proveedores} isLoading={isLoading} emptyMessage="No hay proveedores" />
        </div>
      </div>

      <Modal isOpen={showModal} onClose={() => setShowModal(false)} title={selected ? 'Editar Proveedor' : 'Nuevo Proveedor'}>
        <form onSubmit={handleSave} className="space-y-4">
          <Input label="Nombre *" required value={form.nombre} onChange={(e) => setForm({ ...form, nombre: e.target.value })} />
          <Input label="Telefono *" required value={form.telefono} onChange={(e) => setForm({ ...form, telefono: e.target.value })} />
          <Input label="Email" type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          <Input label="Direccion" value={form.direccion} onChange={(e) => setForm({ ...form, direccion: e.target.value })} />
          <Input label="Persona de contacto" value={form.contacto} onChange={(e) => setForm({ ...form, contacto: e.target.value })} />
          <div className="flex gap-3 pt-2">
            <Button variant="secondary" type="button" onClick={() => setShowModal(false)} className="flex-1">Cancelar</Button>
            <Button type="submit" isLoading={isSaving} className="flex-1">{selected ? 'Actualizar' : 'Crear'}</Button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog isOpen={showDelete} onClose={() => setShowDelete(false)} onConfirm={handleDelete} title="Eliminar Proveedor" message={`Eliminar a ${selected?.nombre}?`} confirmText="Eliminar" />
    </Layout>
  );
}
