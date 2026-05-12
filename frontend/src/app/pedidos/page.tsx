'use client';

import { useState, useEffect } from 'react';
import Layout from '@/components/Layout';
import api from '@/lib/api';
import toast from 'react-hot-toast';
import { HiPlus, HiPencil, HiTrash, HiCheck, HiCalendar, HiViewList } from 'react-icons/hi';
import Button from '@/components/ui/Button';
import Input from '@/components/ui/Input';
import Select from '@/components/ui/Select';
import Modal from '@/components/ui/Modal';
import Table from '@/components/ui/Table';
import Badge from '@/components/ui/Badge';
import ConfirmDialog from '@/components/ui/ConfirmDialog';
import Calendar from '@/components/Calendar';

const ESTADO_COLORS: any = {
  pendiente: '#F59E0B',
  preparacion: '#3B82F6',
  entregado: '#10B981',
  cancelado: '#6B7280',
};

export default function PedidosPage() {
  const [pedidos, setPedidos] = useState<any[]>([]);
  const [fechasEspeciales, setFechasEspeciales] = useState<any[]>([]);
  const [clientes, setClientes] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [view, setView] = useState<'calendario' | 'lista'>('calendario');
  const [page, setPage] = useState(1);
  const [totalCount, setTotalCount] = useState(0);
  const [showModal, setShowModal] = useState(false);
  const [showDelete, setShowDelete] = useState(false);
  const [showDetail, setShowDetail] = useState(false);
  const [selected, setSelected] = useState<any>(null);
  const [detailEvent, setDetailEvent] = useState<any>(null);
  const [isSaving, setIsSaving] = useState(false);

  const [form, setForm] = useState({
    cliente: '', fecha_entrega: '', hora_entrega: '', descripcion: '',
    direccion_entrega: '', notas: '', adelanto: '0', total: '0', estado: 'pendiente',
  });

  useEffect(() => { fetchAll(); }, [page]);

  const fetchAll = async () => {
    try {
      const [p, f, c] = await Promise.all([
        api.get('/pedidos/', { params: { page_size: 500 } }),
        api.get('/fechas-especiales/', { params: { page_size: 100 } }),
        api.get('/clientes/', { params: { page_size: 200 } }),
      ]);
      const pedidosData = p.data.results || p.data;
      setPedidos(pedidosData);
      setTotalCount(p.data.count || pedidosData.length);
      setFechasEspeciales(f.data.results || f.data);
      setClientes(c.data.results || c.data);
    } catch (error) { toast.error('Error al cargar datos'); }
    finally { setIsLoading(false); }
  };

  const openCreate = () => {
    setSelected(null);
    setForm({ cliente: '', fecha_entrega: '', hora_entrega: '', descripcion: '', direccion_entrega: '', notas: '', adelanto: '0', total: '0', estado: 'pendiente' });
    setShowModal(true);
  };

  const openEdit = (p: any) => {
    setSelected(p);
    setForm({
      cliente: String(p.cliente), fecha_entrega: p.fecha_entrega, hora_entrega: p.hora_entrega,
      descripcion: p.descripcion, direccion_entrega: p.direccion_entrega, notas: p.notas || '',
      adelanto: String(p.adelanto), total: String(p.total), estado: p.estado,
    });
    setShowModal(true);
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSaving(true);
    const payload = { ...form, cliente: Number(form.cliente), adelanto: Number(form.adelanto), total: Number(form.total) };
    try {
      if (selected) { await api.put(`/pedidos/${selected.id}/`, payload); toast.success('Actualizado'); }
      else { await api.post('/pedidos/', payload); toast.success('Creado'); }
      setShowModal(false); fetchAll();
    } catch (error) { toast.error('Error al guardar'); }
    finally { setIsSaving(false); }
  };

  const marcarEntregado = async (id: number) => {
    try {
      await api.post(`/pedidos/${id}/marcar_entregado/`);
      toast.success('Pedido entregado y venta registrada');
      setShowDetail(false);
      fetchAll();
    } catch (error: any) { toast.error(error.response?.data?.error || 'Error'); }
  };

  const handleDelete = async () => {
    if (!selected) return;
    try { await api.delete(`/pedidos/${selected.id}/`); toast.success('Eliminado'); setShowDelete(false); fetchAll(); }
    catch (error) { toast.error('Error al eliminar'); }
  };

  const estadoVariant = (e: string) => ({ pendiente: 'warning', preparacion: 'info', entregado: 'success', cancelado: 'default' } as any)[e];

  // Eventos para calendario
  const events = [
    ...pedidos.map((p: any) => ({
      id: `p-${p.id}`, date: p.fecha_entrega, title: `${p.cliente_nombre} (${p.hora_entrega?.substring(0, 5)})`,
      color: ESTADO_COLORS[p.estado], type: 'pedido', data: p,
    })),
    ...fechasEspeciales.map((f: any) => ({
      id: `f-${f.id}`, date: f.fecha, title: f.nombre, color: f.color || '#EC4899', type: 'fecha', data: f,
    })),
  ];

  const columns = [
    { key: 'id', label: 'ID', render: (v: number) => `#${v}` },
    { key: 'cliente_nombre', label: 'Cliente' },
    { key: 'fecha_entrega', label: 'Entrega' },
    { key: 'hora_entrega', label: 'Hora' },
    { key: 'total', label: 'Total', render: (v: number) => `S/ ${parseFloat(String(v)).toFixed(2)}` },
    { key: 'estado', label: 'Estado', render: (_: any, r: any) => <Badge variant={estadoVariant(r.estado)}>{r.estado_display}</Badge> },
    { key: 'actions', label: '', render: (_: any, r: any) => (
      <div className="flex gap-1">
        {r.estado !== 'entregado' && r.estado !== 'cancelado' && (
          <button onClick={(e) => { e.stopPropagation(); marcarEntregado(r.id); }} className="p-1.5 rounded hover:bg-green-50" title="Marcar entregado"><HiCheck className="w-4 h-4 text-green-600" /></button>
        )}
        <button onClick={(e) => { e.stopPropagation(); openEdit(r); }} className="p-1.5 rounded hover:bg-gray-100"><HiPencil className="w-4 h-4 text-gray-500" /></button>
        <button onClick={(e) => { e.stopPropagation(); setSelected(r); setShowDelete(true); }} className="p-1.5 rounded hover:bg-red-50"><HiTrash className="w-4 h-4 text-red-500" /></button>
      </div>
    )},
  ];

  return (
    <Layout>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Pedidos y Calendario</h1>
            <p className="text-sm text-gray-500 mt-1">Pedidos programados y fechas especiales</p>
          </div>
          <div className="flex gap-2">
            <div className="flex bg-gray-100 rounded-lg p-1">
              <button onClick={() => setView('calendario')} className={`flex items-center gap-1.5 px-3 py-1.5 rounded text-sm font-medium ${view === 'calendario' ? 'bg-white text-pink-600 shadow-sm' : 'text-gray-600'}`}>
                <HiCalendar className="w-4 h-4" />Calendario
              </button>
              <button onClick={() => setView('lista')} className={`flex items-center gap-1.5 px-3 py-1.5 rounded text-sm font-medium ${view === 'lista' ? 'bg-white text-pink-600 shadow-sm' : 'text-gray-600'}`}>
                <HiViewList className="w-4 h-4" />Lista
              </button>
            </div>
            <Button onClick={openCreate} icon={<HiPlus className="w-4 h-4" />}>Nuevo Pedido</Button>
          </div>
        </div>

        {view === 'calendario' ? (
          <Calendar
            events={events}
            onEventClick={(ev: any) => { setDetailEvent(ev); setShowDetail(true); }}
          />
        ) : (
          <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
            <Table columns={columns} data={pedidos} isLoading={isLoading} emptyMessage="No hay pedidos" totalCount={totalCount} page={page} onPageChange={setPage} />
          </div>
        )}

        {/* Leyenda */}
        <div className="flex gap-3 text-xs">
          {Object.entries(ESTADO_COLORS).map(([k, v]) => (
            <div key={k} className="flex items-center gap-1.5">
              <div className="w-3 h-3 rounded" style={{ backgroundColor: v as string }} />
              <span className="capitalize text-gray-600">{k}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Modal crear/editar */}
      <Modal isOpen={showModal} onClose={() => setShowModal(false)} title={selected ? 'Editar Pedido' : 'Nuevo Pedido'} size="lg">
        <form onSubmit={handleSave} className="space-y-4">
          <Select label="Cliente *" required options={clientes.map(c => ({ value: c.id, label: c.nombre }))} value={form.cliente} onChange={(e) => setForm({ ...form, cliente: e.target.value })} placeholder="Seleccionar..." />
          <div className="grid grid-cols-2 gap-4">
            <Input label="Fecha Entrega *" type="date" required value={form.fecha_entrega} onChange={(e) => setForm({ ...form, fecha_entrega: e.target.value })} />
            <Input label="Hora *" type="time" required value={form.hora_entrega} onChange={(e) => setForm({ ...form, hora_entrega: e.target.value })} />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Descripcion *</label>
            <textarea required value={form.descripcion} onChange={(e) => setForm({ ...form, descripcion: e.target.value })} rows={2} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-pink-500" />
          </div>
          <Input label="Direccion de entrega *" required value={form.direccion_entrega} onChange={(e) => setForm({ ...form, direccion_entrega: e.target.value })} />
          <div className="grid grid-cols-2 gap-4">
            <Input label="Adelanto" type="number" step="0.01" value={form.adelanto} onChange={(e) => setForm({ ...form, adelanto: e.target.value })} />
            <Input label="Total *" type="number" step="0.01" required value={form.total} onChange={(e) => setForm({ ...form, total: e.target.value })} />
          </div>
          {selected && (
            <Select label="Estado" options={[{ value: 'pendiente', label: 'Pendiente' }, { value: 'preparacion', label: 'En Preparacion' }, { value: 'entregado', label: 'Entregado' }, { value: 'cancelado', label: 'Cancelado' }]} value={form.estado} onChange={(e) => setForm({ ...form, estado: e.target.value })} />
          )}
          <div className="flex gap-3 pt-2">
            <Button variant="secondary" type="button" onClick={() => setShowModal(false)} className="flex-1">Cancelar</Button>
            <Button type="submit" isLoading={isSaving} className="flex-1">{selected ? 'Actualizar' : 'Crear'}</Button>
          </div>
        </form>
      </Modal>

      {/* Modal detalle evento */}
      <Modal isOpen={showDetail} onClose={() => setShowDetail(false)} title={detailEvent?.type === 'pedido' ? 'Detalle Pedido' : 'Fecha Especial'}>
        {detailEvent && detailEvent.type === 'pedido' && (
          <div className="space-y-3">
            <div><p className="text-xs text-gray-500">Cliente</p><p className="font-medium">{detailEvent.data.cliente_nombre}</p></div>
            <div><p className="text-xs text-gray-500">Fecha y Hora</p><p className="font-medium">{detailEvent.data.fecha_entrega} - {detailEvent.data.hora_entrega}</p></div>
            <div><p className="text-xs text-gray-500">Direccion</p><p className="font-medium">{detailEvent.data.direccion_entrega}</p></div>
            <div><p className="text-xs text-gray-500">Descripcion</p><p className="text-sm">{detailEvent.data.descripcion}</p></div>
            <div className="flex justify-between pt-2 border-t">
              <div><p className="text-xs text-gray-500">Total</p><p className="font-bold text-pink-600">S/ {parseFloat(detailEvent.data.total).toFixed(2)}</p></div>
              <Badge variant={estadoVariant(detailEvent.data.estado)}>{detailEvent.data.estado_display}</Badge>
            </div>
            {detailEvent.data.estado !== 'entregado' && detailEvent.data.estado !== 'cancelado' && (
              <Button onClick={() => marcarEntregado(detailEvent.data.id)} className="w-full" icon={<HiCheck className="w-4 h-4" />}>Marcar Entregado</Button>
            )}
          </div>
        )}
        {detailEvent && detailEvent.type === 'fecha' && (
          <div className="space-y-3">
            <div><p className="text-xs text-gray-500">Nombre</p><p className="font-medium">{detailEvent.data.nombre}</p></div>
            <div><p className="text-xs text-gray-500">Fecha</p><p className="font-medium">{detailEvent.data.fecha}</p></div>
            <div><p className="text-xs text-gray-500">Descripcion</p><p className="text-sm">{detailEvent.data.descripcion}</p></div>
          </div>
        )}
      </Modal>

      <ConfirmDialog isOpen={showDelete} onClose={() => setShowDelete(false)} onConfirm={handleDelete} title="Eliminar Pedido" message="Seguro?" confirmText="Eliminar" />
    </Layout>
  );
}
