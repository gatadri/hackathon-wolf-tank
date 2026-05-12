'use client';

import { useState, useEffect } from 'react';
import { useRouter, useParams } from 'next/navigation';
import Layout from '@/components/Layout';
import api from '@/lib/api';
import toast from 'react-hot-toast';
import { HiArrowLeft, HiPhone, HiMail, HiLocationMarker, HiShoppingBag, HiStar, HiCake, HiHeart, HiPlus, HiPencil, HiTrash } from 'react-icons/hi';
import Card from '@/components/ui/Card';
import Badge from '@/components/ui/Badge';
import Button from '@/components/ui/Button';
import Input from '@/components/ui/Input';
import Select from '@/components/ui/Select';
import Modal from '@/components/ui/Modal';
import ConfirmDialog from '@/components/ui/ConfirmDialog';

export default function PerfilClientePage() {
  const router = useRouter();
  const params = useParams();
  const [cliente, setCliente] = useState<any>(null);
  const [historial, setHistorial] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  // Editar notas
  const [editingNotas, setEditingNotas] = useState(false);
  const [notas, setNotas] = useState('');

  // Fechas importantes
  const [showFechaModal, setShowFechaModal] = useState(false);
  const [showDeleteFecha, setShowDeleteFecha] = useState(false);
  const [selectedFecha, setSelectedFecha] = useState<any>(null);
  const [fechaForm, setFechaForm] = useState({ tipo_fecha: 'cumpleanos', fecha: '', descripcion: '' });
  const [isSaving, setIsSaving] = useState(false);

  useEffect(() => { fetchCliente(); }, [params.id]);

  const fetchCliente = async () => {
    try {
      const response = await api.get(`/clientes/${params.id}/historial/`);
      setCliente(response.data.cliente);
      setHistorial(response.data.historial || []);
      setNotas(response.data.cliente.notas || '');
    } catch (error) { toast.error('Error al cargar cliente'); }
    finally { setIsLoading(false); }
  };

  const saveNotas = async () => {
    try {
      await api.patch(`/clientes/${params.id}/`, { notas });
      toast.success('Notas actualizadas');
      setEditingNotas(false);
      fetchCliente();
    } catch (error) { toast.error('Error al guardar'); }
  };

  const openAddFecha = () => {
    setSelectedFecha(null);
    setFechaForm({ tipo_fecha: 'cumpleanos', fecha: '', descripcion: '' });
    setShowFechaModal(true);
  };

  const openEditFecha = (f: any) => {
    setSelectedFecha(f);
    setFechaForm({ tipo_fecha: f.tipo_fecha, fecha: f.fecha, descripcion: f.descripcion || '' });
    setShowFechaModal(true);
  };

  const handleSaveFecha = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSaving(true);
    const payload = { ...fechaForm, cliente: Number(params.id) };
    try {
      if (selectedFecha) {
        await api.put(`/fechas-importantes/${selectedFecha.id}/`, payload);
        toast.success('Fecha actualizada');
      } else {
        await api.post('/fechas-importantes/', payload);
        toast.success('Fecha agregada');
      }
      setShowFechaModal(false);
      fetchCliente();
    } catch (error) { toast.error('Error al guardar'); }
    finally { setIsSaving(false); }
  };

  const handleDeleteFecha = async () => {
    if (!selectedFecha) return;
    try {
      await api.delete(`/fechas-importantes/${selectedFecha.id}/`);
      toast.success('Fecha eliminada');
      setShowDeleteFecha(false);
      fetchCliente();
    } catch (error) { toast.error('Error al eliminar'); }
  };

  if (isLoading || !cliente) {
    return <Layout><div className="flex justify-center py-12"><svg className="animate-spin h-8 w-8 text-pink-600" viewBox="0 0 24 24"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" /><path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" /></svg></div></Layout>;
  }

  return (
    <Layout>
      <div className="space-y-6">
        <button onClick={() => router.back()} className="flex items-center gap-2 text-sm text-gray-600 hover:text-gray-900">
          <HiArrowLeft className="w-4 h-4" /> Volver
        </button>

        {/* Header */}
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <div className="flex items-start gap-4">
            <div className="w-16 h-16 rounded-full bg-pink-100 flex items-center justify-center text-2xl font-bold text-pink-700">
              {cliente.nombre.charAt(0).toUpperCase()}
            </div>
            <div className="flex-1">
              <div className="flex items-center gap-3">
                <h1 className="text-2xl font-bold text-gray-900">{cliente.nombre}</h1>
                {cliente.es_vip && <Badge variant="warning"><HiStar className="inline w-3 h-3 mr-1" />VIP</Badge>}
                {cliente.es_frecuente && <Badge variant="success">Frecuente</Badge>}
              </div>
              <div className="mt-3 flex flex-wrap gap-4 text-sm text-gray-600">
                <div className="flex items-center gap-1.5"><HiPhone className="w-4 h-4" />{cliente.telefono}</div>
                {cliente.email && <div className="flex items-center gap-1.5"><HiMail className="w-4 h-4" />{cliente.email}</div>}
                {cliente.direccion && <div className="flex items-center gap-1.5"><HiLocationMarker className="w-4 h-4" />{cliente.direccion}</div>}
              </div>
            </div>
          </div>
          <div className="grid grid-cols-3 gap-4 mt-6 pt-6 border-t">
            <div className="text-center"><p className="text-xs text-gray-500">Compras</p><p className="text-2xl font-bold text-gray-900">{cliente.total_compras}</p></div>
            <div className="text-center"><p className="text-xs text-gray-500">Total Gastado</p><p className="text-2xl font-bold text-pink-600">S/ {parseFloat(cliente.total_gastado || 0).toFixed(2)}</p></div>
            <div className="text-center"><p className="text-xs text-gray-500">Cliente desde</p><p className="text-sm font-semibold text-gray-900 mt-1">{new Date(cliente.created_at).toLocaleDateString('es-ES')}</p></div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Fechas importantes */}
          <Card title="Fechas Importantes" actions={<Button size="sm" onClick={openAddFecha} icon={<HiPlus className="w-3 h-3" />}>Agregar</Button>}>
            {cliente.fechas_importantes?.length === 0 ? (
              <p className="text-sm text-gray-400 text-center py-4">Sin fechas registradas</p>
            ) : (
              <div className="space-y-3">
                {cliente.fechas_importantes?.map((f: any) => (
                  <div key={f.id} className="flex items-center gap-3 p-3 bg-gray-50 rounded-lg group">
                    {f.tipo_fecha === 'cumpleanos' ? <HiCake className="w-5 h-5 text-pink-600" /> : <HiHeart className="w-5 h-5 text-red-500" />}
                    <div className="flex-1">
                      <p className="text-sm font-medium">{f.tipo_fecha_display || f.tipo_fecha}</p>
                      <p className="text-xs text-gray-500">{new Date(f.fecha).toLocaleDateString('es-ES')} {f.descripcion && `- ${f.descripcion}`}</p>
                    </div>
                    <div className="hidden group-hover:flex gap-1">
                      <button onClick={() => openEditFecha(f)} className="p-1 rounded hover:bg-gray-200"><HiPencil className="w-3.5 h-3.5 text-gray-500" /></button>
                      <button onClick={() => { setSelectedFecha(f); setShowDeleteFecha(true); }} className="p-1 rounded hover:bg-red-50"><HiTrash className="w-3.5 h-3.5 text-red-500" /></button>
                    </div>
                    {f.es_proximo && <Badge variant="warning">En {f.dias_hasta_fecha} dias</Badge>}
                  </div>
                ))}
              </div>
            )}
          </Card>

          {/* Notas */}
          <Card title="Notas" actions={
            editingNotas
              ? <div className="flex gap-2"><Button size="sm" onClick={saveNotas}>Guardar</Button><Button size="sm" variant="ghost" onClick={() => { setEditingNotas(false); setNotas(cliente.notas || ''); }}>Cancelar</Button></div>
              : <Button size="sm" variant="ghost" onClick={() => setEditingNotas(true)} icon={<HiPencil className="w-3 h-3" />}>Editar</Button>
          }>
            {editingNotas ? (
              <textarea value={notas} onChange={(e) => setNotas(e.target.value)} rows={4} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-pink-500" placeholder="Escribe notas sobre este cliente..." />
            ) : (
              <p className="text-sm text-gray-600">{cliente.notas || 'Sin notas'}</p>
            )}
          </Card>
        </div>

        {/* Timeline compras */}
        <Card title="Historial de Compras">
          {historial.length === 0 ? (
            <p className="text-sm text-gray-400 text-center py-4">Sin compras registradas</p>
          ) : (
            <div className="space-y-3">
              {historial.map((v: any) => (
                <div key={v.id} className="flex items-start gap-3 p-3 border-l-2 border-pink-500 bg-gray-50 rounded-r-lg">
                  <HiShoppingBag className="w-5 h-5 text-pink-600 mt-0.5" />
                  <div className="flex-1">
                    <div className="flex items-center justify-between">
                      <p className="text-sm font-medium">Venta #{v.id}</p>
                      <span className="text-sm font-bold text-pink-600">S/ {parseFloat(v.total).toFixed(2)}</span>
                    </div>
                    <p className="text-xs text-gray-500 mt-0.5">{new Date(v.created_at).toLocaleString('es-ES')}</p>
                    <Badge variant={v.estado === 'completado' ? 'success' : 'warning'}>{v.estado_display || v.estado}</Badge>
                  </div>
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>

      {/* Modal fecha importante */}
      <Modal isOpen={showFechaModal} onClose={() => setShowFechaModal(false)} title={selectedFecha ? 'Editar Fecha' : 'Agregar Fecha Importante'} size="sm">
        <form onSubmit={handleSaveFecha} className="space-y-4">
          <Select label="Tipo *" required options={[{ value: 'cumpleanos', label: 'Cumpleanos' }, { value: 'aniversario', label: 'Aniversario' }, { value: 'otro', label: 'Otro' }]} value={fechaForm.tipo_fecha} onChange={(e) => setFechaForm({ ...fechaForm, tipo_fecha: e.target.value })} />
          <Input label="Fecha *" type="date" required value={fechaForm.fecha} onChange={(e) => setFechaForm({ ...fechaForm, fecha: e.target.value })} />
          <Input label="Descripcion" value={fechaForm.descripcion} onChange={(e) => setFechaForm({ ...fechaForm, descripcion: e.target.value })} placeholder="Ej: Cumpleanos de su esposa" />
          <div className="flex gap-3">
            <Button variant="secondary" type="button" onClick={() => setShowFechaModal(false)} className="flex-1">Cancelar</Button>
            <Button type="submit" isLoading={isSaving} className="flex-1">{selectedFecha ? 'Actualizar' : 'Agregar'}</Button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog isOpen={showDeleteFecha} onClose={() => setShowDeleteFecha(false)} onConfirm={handleDeleteFecha} title="Eliminar Fecha" message="Eliminar esta fecha importante?" confirmText="Eliminar" />
    </Layout>
  );
}
