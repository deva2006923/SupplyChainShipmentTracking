class ScanEvent:

    def __init__(self, scan_event_id, shipment_id, hub_id, scan_time, scan_status):
        self.scan_event_id = scan_event_id
        self.shipment_id = shipment_id
        self.hub_id = hub_id
        self.scan_time = scan_time
        self.scan_status = scan_status