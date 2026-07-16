/**
 * Shared by every role dashboard. Loads the KPI summary + a couple of
 * analytics charts. Individual dashboard templates can call
 * loadDashboardCommon() and then layer their own role-specific widgets.
 */
async function loadDashboardCommon() {
  try {
    const summary = await API.json("/dashboard/summary");
    const map = {
      kpiChemicals: summary.total_chemicals,
      kpiBatches: summary.total_batches,
      kpiWarehouses: summary.total_warehouses,
      kpiActiveShipments: summary.active_shipments,
      kpiPendingCustoms: summary.pending_customs,
      kpiPendingExports: summary.pending_exports,
      kpiUnresolvedAlerts: summary.unresolved_alerts,
      kpiCriticalAlerts: summary.critical_alerts,
    };
    Object.entries(map).forEach(([id, value]) => {
      const el = document.getElementById(id);
      if (el) el.textContent = value ?? 0;
    });
  } catch (e) { console.error(e); }

  try {
    const breakdown = await API.json("/dashboard/batch-status-breakdown");
    renderChart("batchStatusChart", "doughnut",
      breakdown.map(r => r.status), breakdown.map(r => r.count), PALETTE);
  } catch (e) { console.error(e); }

  try {
    const shipments = await API.json("/dashboard/shipment-status-breakdown");
    renderChart("shipmentStatusChart", "bar",
      shipments.map(r => r.status), shipments.map(r => r.count), PALETTE);
  } catch (e) { console.error(e); }

  try {
    const alertTrend = await API.json("/dashboard/alert-trend");
    renderChart("alertTrendChart", "doughnut",
      alertTrend.map(r => r.severity), alertTrend.map(r => r.count),
      ["#64748b", "#f59e0b", "#dc2626"]);
  } catch (e) { console.error(e); }
}

document.addEventListener("DOMContentLoaded", loadDashboardCommon);
