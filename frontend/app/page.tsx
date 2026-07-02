import Hero from "@/components/Hero";
import FeaturedProducts from "@/components/FeaturedProducts";
import HowItWorks from "@/components/HowItWorks";
import Footer from "@/components/Footer";

export default function HomePage() {
  return (
    <main className="min-h-screen bg-thrift-cream">
      <Hero />
      <FeaturedProducts />
      <HowItWorks />
      <Footer />
    </main>
  );
}
