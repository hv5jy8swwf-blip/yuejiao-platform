<template>
  <div class="home-page">
    <div class="bg-glow bg-glow--cyan"></div>
    <div class="bg-glow bg-glow--purple"></div>
    <NavHeader />
    <SideNav />
    <HeroSection />
    <ServiceSection />
    <ScenariosSection />
    <CourseSection />
    <PolicySection />
    <AboutSection />
    <CtaSection />
    <FooterSection />
    <ChatWidget />
  </div>
</template>

<script setup lang="ts">
import NavHeader from './components/NavHeader.vue'
import SideNav from './components/SideNav.vue'
import HeroSection from './components/HeroSection.vue'
import ServiceSection from './components/ServiceSection.vue'
import ScenariosSection from './components/ScenariosSection.vue'
import CourseSection from './components/CourseSection.vue'
import PolicySection from './components/PolicySection.vue'
import AboutSection from './components/AboutSection.vue'
import CtaSection from './components/CtaSection.vue'
import FooterSection from './components/FooterSection.vue'
import ChatWidget from './components/ChatWidget.vue'
</script>

<style scoped>
.home-page {
  position: relative;
  min-height: 100vh;
  background: linear-gradient(180deg, #0F172A 0%, #1E293B 50%, #0F172A 100%);
  overflow-x: hidden;
}

.bg-glow {
  position: fixed;
  border-radius: 50%;
  pointer-events: none;
  z-index: 0;
}

.bg-glow--cyan {
  top: -200px;
  left: -200px;
  width: 600px;
  height: 600px;
  background: radial-gradient(circle, rgba(6, 182, 212, 0.15), transparent 70%);
}

.bg-glow--purple {
  bottom: -300px;
  right: -300px;
  width: 800px;
  height: 800px;
  background: radial-gradient(circle, rgba(139, 92, 246, 0.12), transparent 70%);
}
</style>
