'use client';

import { useState, useEffect } from 'react';
import Layout from '@/components/Layout';
import api from '@/lib/api';
import toast from 'react-hot-toast';
import { HiSearch, HiCheckCircle, HiXCircle, HiPlus, HiTicket } from 'react-icons/hi';
import Button from '@/components/ui/Button';
import Input from '@/components/ui/Input';
import Select from '@/components/ui/Select';
import Modal from '@/components/ui/Modal';
import Table from '@/components/ui/Table';
import Badge from '@/components/ui/Badge';
import Card from '@/components/ui/Card';

export default function CuponesPage() {
  const [cupones, setCupones] = useState<any[]>([]);
  const [clientes, setClientes] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [page, setPage] = useState(1);
  const [totalCount, setTotalCount] = useState(0);
  const [codigoValidar, setCodigoValidar] = useState('');
  const [validationResult, setValidationResult] = useState<any>(null);
  const [showModal, setShowModal] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [filtro, setFiltro] = useState('todos');
  const [form, setForm] = useState({ cliente: '', descuento: '10', dias_expiracion: '90' });

  useEffect(() => { fetchCupones(); fetchClientes(); }, [filtro, page]);
  useEffect(() => { setPage(1); }, [filtro]);

  const fetchCupones = async () => {
    try {
      const params: any = { page };
      if (filtro === 'disponibles') params.usado = 'false';
      if (filtro === 'usados') params.usado = 'true';
      const response = await api.get('/cupones/', { params });
      const results = response.data.results || response.data;
      setCupones(results);
      setTotalCount(response.data.count || results.length);
    } catch (error) { toast.error('Error al cargar cupones'); }
    finally { setIsLoading(false); }
  };

  const fetchClientes = async () => {
    try {
      const response = await api.get('/clientes/', { params: { page_size: 200 } });
      setClientes(response.data.results || response.data);
    } catch (error) {}
  };

  const validarCupon = async () => {
    if (!codigoValidar) return;
    try {
      const response = await api.post('/cupones/validar/', { codigo: codigoValidar.toUpperCase() });
      setValidationResult(response.data);
    } catch (error) { setValidationResult({ valido: false, mensaje: 'Error al validar' }); }
  };

  const handleGenerar = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSaving(true);
    try {
      await api.post('/cupones/', {
        cliente: Number(form.cliente),
        descuento: Number(form.descuento),
        dias_expiracion: Number(form.dias_expiracion),
      });
      toast.success('Cupon generado');
      setShowModal(false);
      setForm({ cliente: '', descuento: '10', dias_expiracion: '90' });
      fetchCupones();
    } catch (error: any) {
      toast.error(error.response?.data?.error || 'Error al generar');
    } finally { setIsSaving(false); }
  };

  const columns = [
    { key: 'codigo', label: 'Codigo', render: (val: string) => <span className="font-mono font-bold text-pink-600">{val}</span> },
    { key: 'cliente_nombre', label: 'Cliente' },
    { key: 'descuento', label: 'Descuento', render: (val: number) => <span className="font-semibold">S/ {parseFloat(String(val)).toFixed(2)}</span> },
    { key: 'fecha_expiracion', label: 'Expira', render: (val: string) => new Date(val).toLocaleDateString('es-ES') },
    { key: 'estado', label: 'Estado', render: (_: any, row: any) => (
      row.usado
        ? <Badge variant="default">Usado</Badge>
        : row.es_valido?.valido
          ? <Badge variant="success">Disponible</Badge>
          : <Badge variant="danger">Expirado</Badge>
    )},
    { key: 'venta_uso', label: 'Canjeado en', render: (val: number | null, row: any) => row.usado && row.fecha_uso ? (
      <div className="text-xs">
        <div>Venta #{val || '-'}</div>
        <div className="text-gray-400">{new Date(row.fecha_uso).toLocaleDateString('es-ES')}</div>
      </div>
    ) : '-' },
    { key: 'created_at', label: 'Creado', render: (val: string) => new Date(val).toLocaleDateString('es-ES') },
  ];

  const statsTotal = cupones.length;
  const statsDisponibles = cupones.filter((c: any) => !c.usado).length;
  const statsUsados = cupones.filter((c: any) => c.usado).length;

  return (
    <Layout>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Cupones y Fidelizacion</h1>
            <p className="text-sm text-gray-500 mt-1">Sistema de cupones</p>
          </div>
          <Button onClick={() => setShowModal(true)} icon={<HiPlus className="w-4 h-4" />}>Generar Cupon</Button>
        </div>

        {/* Stats */}
        <div className="grid grid-cols-3 gap-4">
          <div className="bg-white rounded-xl border border-gray-200 p-4 flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-pink-100 flex items-center justify-center"><HiTicket className="w-5 h-5 text-pink-600" /></div>
            <div><p className="text-xs text-gray-500">Total</p><p className="text-lg font-bold">{statsTotal}</p></div>
          </div>
          <div className="bg-white rounded-xl border border-gray-200 p-4 flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-green-100 flex items-center justify-center"><HiCheckCircle className="w-5 h-5 text-green-600" /></div>
            <div><p className="text-xs text-gray-500">Disponibles</p><p className="text-lg font-bold">{statsDisponibles}</p></div>
          </div>
          <div className="bg-white rounded-xl border border-gray-200 p-4 flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-gray-100 flex items-center justify-center"><HiXCircle className="w-5 h-5 text-gray-600" /></div>
            <div><p className="text-xs text-gray-500">Usados</p><p className="text-lg font-bold">{statsUsados}</p></div>
          </div>
        </div>

        {/* Validar */}
        <Card title="Validar Cupon">
          <div className="flex gap-3 items-end">
            <div className="flex-1">
              <Input label="Codigo" value={codigoValidar} onChange={(e) => setCodigoValidar(e.target.value.toUpperCase())} placeholder="XXXXXXXX" />
            </div>
            <Button onClick={validarCupon} icon={<HiSearch className="w-4 h-4" />}>Validar</Button>
          </div>
          {validationResult && (
            <div className={`mt-3 flex items-center gap-2 p-3 rounded-lg ${validationResult.valido ? 'bg-green-50' : 'bg-red-50'}`}>
              {validationResult.valido ? <HiCheckCircle className="w-5 h-5 text-green-600" /> : <HiXCircle className="w-5 h-5 text-red-600" />}
              <span className={`text-sm font-medium ${validationResult.valido ? 'text-green-700' : 'text-red-700'}`}>
                {validationResult.mensaje}
                {validationResult.cupon && ` - Cliente: ${validationResult.cupon.cliente_nombre} - Descuento: S/ ${parseFloat(validationResult.cupon.descuento).toFixed(2)}`}
              </span>
            </div>
          )}
        </Card>

        {/* Filtros */}
        <div className="flex gap-2">
          {[
            { k: 'todos', l: 'Todos' },
            { k: 'disponibles', l: 'Disponibles' },
            { k: 'usados', l: 'Usados' },
          ].map(f => (
            <button key={f.k} onClick={() => setFiltro(f.k)} className={`px-4 py-2 text-sm rounded-lg font-medium transition ${filtro === f.k ? 'bg-pink-100 text-pink-700' : 'bg-white text-gray-600 hover:bg-gray-50'}`}>
              {f.l}
            </button>
          ))}
        </div>

        {/* Tabla */}
        <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
          <Table columns={columns} data={cupones} isLoading={isLoading} emptyMessage="No hay cupones" totalCount={totalCount} page={page} onPageChange={setPage} />
        </div>
      </div>

      {/* Modal generar cupon */}
      <Modal isOpen={showModal} onClose={() => setShowModal(false)} title="Generar Cupon Manual">
        <form onSubmit={handleGenerar} className="space-y-4">
          <Select label="Cliente *" required options={clientes.map(c => ({ value: c.id, label: c.nombre }))} value={form.cliente} onChange={(e) => setForm({ ...form, cliente: e.target.value })} placeholder="Seleccionar cliente..." />
          <Input label="Monto de descuento (S/) *" type="number" step="0.01" min="1" required value={form.descuento} onChange={(e) => setForm({ ...form, descuento: e.target.value })} />
          <Input label="Dias hasta expiracion *" type="number" min="1" required value={form.dias_expiracion} onChange={(e) => setForm({ ...form, dias_expiracion: e.target.value })} />
          <div className="flex gap-3 pt-2">
            <Button variant="secondary" type="button" onClick={() => setShowModal(false)} className="flex-1">Cancelar</Button>
            <Button type="submit" isLoading={isSaving} className="flex-1">Generar</Button>
          </div>
        </form>
      </Modal>
    </Layout>
  );
}
