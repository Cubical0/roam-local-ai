export const NAV_LINKS = [
  { label: "Experiences", href: "#experiences" },
  { label: "Stories", href: "#about" },
  { label: "Contact", href: "#contact" },
];

const photo = (id, w) => `https://images.unsplash.com/photo-${id}?auto=format&fit=crop&q=80&w=${w}`;

export const HERO_IMAGE = photo("1464822759023-fed622ff2c3b", 2000);

export const EXPERIENCES = [
  { title: "Mountain escapes", category: "Trekking and hiking", image: photo("1464822759023-fed622ff2c3b", 900), description: "Find your way to breathtaking views and hidden trails." },
  { title: "Under the stars", category: "Camping and glamping", image: photo("1478131143081-80f7f84ca84d", 900), description: "Slow down, unplug, and reconnect with the outdoors." },
  { title: "Hidden getaways", category: "Weekend escapes", image: photo("1470770841072-f978cf4d019e", 900), description: "Discover places that make ordinary weekends special." },
];

export const TESTIMONIALS = [
  { name: "Emily R.", rating: 5, review: "The best adventure I've ever had! The guides were knowledgeable and the scenery was breathtaking." },
  { name: "David K.", rating: 4, review: "I was a bit skeptical at first, but the experience exceeded my expectations. The guides were friendly and the activities were challenging but fun." },
  { name: "Sarah T.", rating: 5, review: "I loved every minute of it! The guides were knowledgeable and the scenery was stunning. I would highly recommend this experience to anyone." },
  { name: "Yuvraj Boss Hai", rating: 5, review: "The adventure was life-changing! The guides were experienced and the scenery was breathtaking. I would highly recommend this experience to anyone." },
  { name: "John D.", rating: 4, review: "I was a bit hesitant at first, but the experience exceeded my expectations. The guides were friendly and the activities were challenging but fun." },
];