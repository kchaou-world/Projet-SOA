package tn.uvt.ainsfax.service;

import org.w3c.dom.Document;
import org.w3c.dom.Element;
import org.xml.sax.InputSource;
import tn.uvt.ainsfax.domain.ZoneDto;

import javax.xml.XMLConstants;
import javax.xml.parsers.DocumentBuilderFactory;
import javax.xml.transform.stream.StreamSource;
import javax.xml.validation.SchemaFactory;
import javax.xml.xpath.XPath;
import javax.xml.xpath.XPathConstants;
import javax.xml.xpath.XPathFactory;
import java.io.ByteArrayInputStream;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

public final class ZoneCatalogService {
    private ZoneCatalogService() { }

    public static void validateCatalog() {
        try (InputStream xml = resource("/catalogue/zones.xml");
             InputStream xsd = resource("/catalogue/zones.xsd")) {
            var schema = SchemaFactory.newInstance(XMLConstants.W3C_XML_SCHEMA_NS_URI)
                    .newSchema(new StreamSource(xsd));
            var validator = schema.newValidator();
            validator.setProperty(XMLConstants.ACCESS_EXTERNAL_DTD, "");
            validator.setProperty(XMLConstants.ACCESS_EXTERNAL_SCHEMA, "");
            validator.validate(new StreamSource(xml));
        } catch (Exception ex) {
            throw new IllegalStateException("Catalogue XML invalide par rapport à zones.xsd", ex);
        }
    }

    public static List<ZoneDto> findZones(boolean prioritiesOnly) {
        try (InputStream input = resource("/catalogue/zones.xml")) {
            Document document = parse(input);
            XPath xpath = XPathFactory.newInstance().newXPath();
            String expression = prioritiesOnly
                    ? "/catalogue/zone[number(risqueBase) >= 65]"
                    : "/catalogue/zone";
            var nodes = (org.w3c.dom.NodeList) xpath.evaluate(expression, document, XPathConstants.NODESET);
            List<ZoneDto> zones = new ArrayList<>();
            for (int i = 0; i < nodes.getLength(); i++) {
                Element zone = (Element) nodes.item(i);
                zones.add(new ZoneDto(zone.getAttribute("code"), text(zone, "nom"),
                        text(zone, "delegation"), Integer.parseInt(text(zone, "population")),
                        Integer.parseInt(text(zone, "risqueBase"))));
            }
            return zones;
        } catch (Exception ex) {
            throw new IllegalStateException("Lecture du catalogue des zones impossible", ex);
        }
    }

    public static boolean contains(String code) {
        return findZones(false).stream().anyMatch(z -> z.code().equalsIgnoreCase(code));
    }

    public static String xml() { return readText("/catalogue/zones.xml"); }
    public static String xsd() { return readText("/catalogue/zones.xsd"); }

    private static String text(Element parent, String name) {
        return parent.getElementsByTagName(name).item(0).getTextContent().trim();
    }
    private static InputStream resource(String path) {
        InputStream input = ZoneCatalogService.class.getResourceAsStream(path);
        if (input == null) throw new IllegalStateException("Ressource absente : " + path);
        return input;
    }
    private static String readText(String path) {
        try (InputStream input = resource(path)) {
            return new String(input.readAllBytes(), StandardCharsets.UTF_8);
        } catch (Exception ex) { throw new IllegalStateException(ex); }
    }
    private static Document parse(InputStream input) throws Exception {
        var factory = DocumentBuilderFactory.newInstance();
        factory.setFeature("http://apache.org/xml/features/disallow-doctype-decl", true);
        factory.setFeature("http://xml.org/sax/features/external-general-entities", false);
        factory.setFeature("http://xml.org/sax/features/external-parameter-entities", false);
        factory.setAttribute(XMLConstants.ACCESS_EXTERNAL_DTD, "");
        factory.setAttribute(XMLConstants.ACCESS_EXTERNAL_SCHEMA, "");
        return factory.newDocumentBuilder().parse(new InputSource(input));
    }
}
