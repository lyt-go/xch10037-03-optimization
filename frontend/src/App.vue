<template>
  <div class="app-shell">
    <aside class="app-side">
      <h1 class="app-title">放射源安全监管与流转追踪系统</h1>
      <nav class="nav-list">
        <RouterLink v-for="item in navItems" :key="item.path" :to="item.path" class="nav-item">
          {{ item.label }}
        </RouterLink>
      </nav>
    </aside>
    <main class="app-main">
      <header class="app-head">
        <span class="head-desc">辐射安全监管员、使用单位和运输方共同管理放射源流转信息，追踪源项转移记录，核查辐射监测数据后按法规生成监管档案。</span>
      </header>
      <RouterView :key="$route.path" />
    </main>
  </div>
</template>

<script setup lang="ts">
const navItems = [{ label: "运营概览", path: "/" }, { label: "放射源登记", path: "/source_register" }, { label: "转移申请", path: "/transfer_apply" }, { label: "剂量监测", path: "/dose_monitor" }, { label: "屏蔽检查", path: "/shield_inspect" }, { label: "人员剂量", path: "/personnel_dose" }, { label: "源库管理", path: "/storage_vault" }, { label: "应急演练", path: "/emergency_drill" }, { label: "废源处理", path: "/waste_manage" }, { label: "许可证核验", path: "/license_check" }, { label: "运输包装", path: "/transport_package" }, { label: "运输路线", path: "/route_approval" }, { label: "押运计划", path: "/escort_plan" }, { label: "年度审查", path: "/annual_audit" }, { label: "设备校准", path: "/equipment_calib" }, { label: "异常事件", path: "/abnormal_event" }, { label: "培训课程", path: "/training_program" }, { label: "源项退役", path: "/source_retire" }, { label: "边界监测", path: "/boundary_monitor" }, { label: "应急物资", path: "/emergency_supply" }, { label: "监管报告", path: "/regulatory_report" }]
</script>
