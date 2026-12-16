// Map settings and drawing (uses Leaflet; needs an internet connection)
(function () {
  const ESRI = "https://server.arcgisonline.com/ArcGIS/rest/services/";
  const layer = (path, attribution) => L.tileLayer(ESRI + path + "/MapServer/tile/{z}/{y}/{x}", { attribution });

  window.MapView = {
    create(box) {
      if (!window.L) {
        box.textContent = "The map needs an internet connection.";
        return null;
      }
      const map = L.map(box).setView([40.752, -73.978], 12);
      const streets = L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png",
        { attribution: "© OpenStreetMap contributors" });
      const satellite = layer("World_Imagery", "Imagery © Esri");
      const hybrid = L.layerGroup([layer("World_Imagery", "Imagery © Esri"),
        layer("Reference/World_Boundaries_and_Places", "© Esri")]);
      streets.addTo(map);
      L.control.layers({ Map: streets, Satellite: satellite, Hybrid: hybrid }, null, { collapsed: false }).addTo(map);
      return map;
    },

    // One circle per busy area; bigger means more trips
    zones(zones, colour, name) {
      const max = Math.max(1, ...zones.map((z) => z.trips));
      return L.layerGroup(zones.map((z) =>
        L.circleMarker([z.latitude, z.longitude], { radius: 4 + 16 * Math.sqrt(z.trips / max),
          color: "#fff", weight: 1, fillColor: colour, fillOpacity: 0.8 })
          .bindTooltip(`${name}: ${Format.number(z.trips)}`)));
    },
  };
})();
