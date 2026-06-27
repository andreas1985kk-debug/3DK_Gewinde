#Author-Antigravity
#Description-3D-Druck optimierte Trapez- und Sägegewinde mit Toleranzen

import adsk.core, adsk.fusion, traceback
import math

handlers = []
app = adsk.core.Application.get()
ui = app.userInterface
CMD_ID = 'CustomThreadGeneratorCmd'

class CustomThreadCommandCreatedHandler(adsk.core.CommandCreatedEventHandler):
    def __init__(self):
        super().__init__()
    def notify(self, args):
        try:
            cmd = args.command
            cmd.setDialogInitialSize(450, 450)
            inputs = cmd.commandInputs

            # 0. Gewinde-Standard Presets
            preset_input = inputs.addDropDownCommandInput('thread_preset', 'Gewinde-Standard', adsk.core.DropDownStyles.TextListDropDownStyle)
            preset_input.listItems.add('Eigene Werte (Manuell)', True)
            preset_input.listItems.add('3D-Druck Rundgewinde (Pitch 6)', False)
            preset_input.listItems.add('3D-Druck Trapezgewinde (Pitch 4, 45°)', False)
            preset_input.listItems.add('3D-Druck Sägegewinde (Pitch 4, 45°)', False)
            preset_input.listItems.add('IBC S60x6 (2" Auslauf)', False)
            preset_input.listItems.add('IBC S100x8 (3" Auslauf)', False)
            preset_input.listItems.add('IBC Deckel DN150 (S165x7)', False)
            preset_input.listItems.add('IBC Deckel DN225 (S245x6)', False)

            # 1. Zylinderauswahl (Fläche)
            selection_input = inputs.addSelectionInput('cyl_selection', 'Zylinderfläche', 'Wähle eine Zylinderfläche')
            selection_input.addSelectionFilter(adsk.core.SelectionCommandInput.CylindricalFaces)
            selection_input.setSelectionLimits(1, 1)
            
            # 2. Gewindetyp
            thread_type_input = inputs.addDropDownCommandInput('thread_type', 'Gewindetyp', adsk.core.DropDownStyles.TextListDropDownStyle)
            thread_type_input.listItems.add('Trapezgewinde', True)
            thread_type_input.listItems.add('Sägegewinde', False)
            thread_type_input.listItems.add('Rundgewinde', False)

            # 3. Steigung & Länge
            inputs.addValueInput('pitch', 'Steigung', 'mm', adsk.core.ValueInput.createByString('4 mm'))
            inputs.addValueInput('thread_length', 'Gewindelänge', 'mm', adsk.core.ValueInput.createByString('20 mm'))
            
            # 4. Gewindetiefe
            inputs.addValueInput('thread_depth', 'Gewindetiefe', 'mm', adsk.core.ValueInput.createByString('2.5 mm'))

            # 5. Flankenwinkel
            inputs.addValueInput('angle_1', 'Flankenwinkel 1', 'deg', adsk.core.ValueInput.createByString('30 deg'))
            inputs.addValueInput('angle_2', 'Flankenwinkel 2', 'deg', adsk.core.ValueInput.createByString('30 deg'))

            # 6. FDM Spiel (Toleranz-Kompensation)
            # FloatSpinner erlaubt Hoch/Runter in 0.1 Schritten und manuelle Texteingabe (z.B. 0.25)
            inputs.addFloatSpinnerCommandInput('fdm_clearance', 'FDM Toleranz (Spiel)', 'mm', 0.0, 5.0, 0.1, 0.2)

            # 7. Automatischer Ein-/Auslauf
            inputs.addBoolValueInput('auto_io', 'Automatischer Ein-/Auslauf', True, '', True)

            # InputChanged-Handler anhängen (für Presets)
            onInputChanged = CustomThreadCommandInputChangedHandler()
            cmd.inputChanged.add(onInputChanged)
            handlers.append(onInputChanged)

            # Execute-Handler anhängen
            onExecute = CustomThreadCommandExecuteHandler()
            cmd.execute.add(onExecute)
            handlers.append(onExecute)
        except:
            if ui:
                ui.messageBox('Fehler beim Aufbauen des Dialogs:\n{}'.format(traceback.format_exc()))

class CustomThreadCommandInputChangedHandler(adsk.core.InputChangedEventHandler):
    def __init__(self):
        super().__init__()
    def notify(self, args):
        try:
            inputs = args.inputs
            changed_input = args.input
            
            if changed_input.id == 'thread_preset':
                preset = changed_input.selectedItem.name
                if preset == 'Eigene Werte (Manuell)':
                    return
                
                type_input = inputs.itemById('thread_type')
                pitch_input = inputs.itemById('pitch')
                depth_input = inputs.itemById('thread_depth')
                angle1_input = inputs.itemById('angle_1')
                angle2_input = inputs.itemById('angle_2')
                
                if preset == '3D-Druck Rundgewinde (Pitch 6)':
                    type_input.listItems.item(2).isSelected = True
                    pitch_input.value = 0.6
                    pitch_input.expression = '6 mm'
                    depth_input.value = 0.15
                    depth_input.expression = '1.5 mm'
                    angle1_input.value = 0
                    angle1_input.expression = '0 deg' # Wird ignoriert
                    angle2_input.value = 0
                    angle2_input.expression = '0 deg' # Wird ignoriert
                elif preset == '3D-Druck Trapezgewinde (Pitch 4, 45°)':
                    type_input.listItems.item(0).isSelected = True
                    pitch_input.value = 0.4
                    pitch_input.expression = '4 mm'
                    depth_input.value = 0.2
                    depth_input.expression = '2 mm'
                    angle1_input.value = math.radians(90)
                    angle1_input.expression = '90 deg'
                    angle2_input.value = math.radians(90)
                    angle2_input.expression = '90 deg'
                elif preset == '3D-Druck Sägegewinde (Pitch 4, 45°)':
                    type_input.listItems.item(1).isSelected = True
                    pitch_input.value = 0.4
                    pitch_input.expression = '4 mm'
                    depth_input.value = 0.2
                    depth_input.expression = '2 mm'
                    angle1_input.value = math.radians(45)
                    angle1_input.expression = '45 deg'
                    angle2_input.value = math.radians(5)
                    angle2_input.expression = '5 deg'
                elif preset.startswith('IBC'):
                    type_input.listItems.item(1).isSelected = True 
                    angle1_input.value = math.radians(30)
                    angle1_input.expression = '30 deg'
                    angle2_input.value = math.radians(3)
                    angle2_input.expression = '3 deg'
                    
                    if preset == 'IBC S60x6 (2" Auslauf)':
                        pitch_input.value = 0.6
                        pitch_input.expression = '6 mm'
                        depth_input.value = 0.245
                        depth_input.expression = '2.45 mm'
                    elif preset == 'IBC S100x8 (3" Auslauf)':
                        pitch_input.value = 0.8
                        pitch_input.expression = '8 mm'
                        depth_input.value = 0.32
                        depth_input.expression = '3.2 mm'
                    elif preset == 'IBC Deckel DN150 (S165x7)':
                        pitch_input.value = 0.7
                        pitch_input.expression = '7 mm'
                        depth_input.value = 0.28
                        depth_input.expression = '2.8 mm'
                    elif preset == 'IBC Deckel DN225 (S245x6)':
                        pitch_input.value = 0.6
                        pitch_input.expression = '6 mm'
                        depth_input.value = 0.245
                        depth_input.expression = '2.45 mm'
        except:
            if ui:
                ui.messageBox('Fehler beim Ändern der Werte:\n{}'.format(traceback.format_exc()))

class CustomThreadCommandExecuteHandler(adsk.core.CommandEventHandler):
    def __init__(self):
        super().__init__()
    def notify(self, args):
        try:
            inputs = args.command.commandInputs
            
            # Auslesen der Werte
            cyl_sel = inputs.itemById('cyl_selection')
            face = cyl_sel.selection(0).entity if cyl_sel.selectionCount > 0 else None
            
            thread_type = inputs.itemById('thread_type').selectedItem.name
            
            pitch_cm = inputs.itemById('pitch').value
            length_cm = inputs.itemById('thread_length').value
            depth_cm = inputs.itemById('thread_depth').value
            angle_1_rad = inputs.itemById('angle_1').value
            angle_2_rad = inputs.itemById('angle_2').value
            fdm_clearance_cm = inputs.itemById('fdm_clearance').value

            if thread_type == 'Trapezgewinde':
                # Bei Trapezgewinde ist der eingegebene Winkel der Gesamt-Profilwinkel (z.B. 30°).
                # Die Flanken im Schnitt benötigen jedoch den halben Winkel (15°).
                angle_1_rad = angle_1_rad / 2
                angle_2_rad = angle_2_rad / 2

            if not face:
                ui.messageBox('Keine Zylinderfläche ausgewählt.')
                return
                
            cyl = adsk.core.Cylinder.cast(face.geometry)
            if not cyl:
                ui.messageBox('Die ausgewählte Fläche ist kein Zylinder.')
                return
                
            radius = cyl.radius # In cm
            
            design = adsk.fusion.Design.cast(app.activeProduct)
            rootComp = design.rootComponent
            
            # -------------------------------------------------------------
            # PHASE 2: Polygon berechnen (in 3D-Modellkoordinaten relativ zum Zylinder)
            # -------------------------------------------------------------
            # --- 1. AUTOMATISCHE INNEN-/AUSSENGEWINDE-ERKENNUNG ---
            evaluator = face.evaluator
            p_eval = face.pointOnFace
            _, normal = evaluator.getNormalAtPoint(p_eval)
            
            # Basis-Zylinderachse
            z_axis = cyl.axis
            raw_origin = cyl.origin
            
            # Radialvektor am Punkt p_eval berechnen
            v_axis_to_point = adsk.core.Vector3D.create(p_eval.x - raw_origin.x, p_eval.y - raw_origin.y, p_eval.z - raw_origin.z)
            dot_z = v_axis_to_point.dotProduct(z_axis)
            z_proj = z_axis.copy()
            z_proj.scaleBy(dot_z)
            v_rad = v_axis_to_point.copy()
            v_rad.subtract(z_proj)
            v_rad.normalize()
            
            dot_normal = v_rad.dotProduct(normal)
            if dot_normal > 0:
                direction_sign = -1  # Außengewinde (fräst nach innen, r wird kleiner)
                thread_loc_str = "Außengewinde (Schraube)"
            else:
                direction_sign = 1 # Innengewinde (fräst nach außen, in die Wand, r wird größer)
                thread_loc_str = "Innengewinde (Mutter)"
                
            clearance = fdm_clearance_cm
            depth = depth_cm + clearance

            if thread_type == 'Rundgewinde':
                # 95% der Steigung! 100% erzeugt Zero-Thickness Kanten (Geometriefehler ASM_INCONS_FACE)
                # Die verbleibenden 5% (ca. 0.15mm) bilden einen winzigen, flachen Steg, der 
                # im 3D-Druck sowieso als runde Spitze verschmilzt.
                w_groove = pitch_cm * 0.95 
                z_front = -w_groove / 2
                z_rear = w_groove / 2
                
                # Tiefe begrenzen, um Undercut zu verhindern
                safe_depth = depth
                if safe_depth > w_groove / 2:
                    safe_depth = w_groove / 2
                    
                z_front_bottom = 0
                z_rear_bottom = 0
            else:
                # Die Rille ist auf der Teilungslinie (halbe Tiefe) genau halbe Steigung breit.
                half_depth = depth / 2
                y_offset_1 = half_depth * math.tan(angle_1_rad)
                y_offset_2 = half_depth * math.tan(angle_2_rad)
                w_pitch = pitch_cm * 0.5
                
                # Öffnungsbreite (Zylinderwand): Die Rille ist hier am breitesten
                z_front = -w_pitch / 2 - y_offset_1 - clearance / 2
                z_rear = w_pitch / 2 + y_offset_2 + clearance / 2
                
                # Sicherheits-Check: Verhindert 'ASM_ILLEGAL_SURFACE' durch Selbstüberschneidung!
                top_width = z_rear - z_front
                if top_width >= pitch_cm - 0.001:
                    ui.messageBox(f"Geometrie-Fehler: Die Gewinderille ist am Rand breiter ({top_width*10:.2f} mm) als die Steigung ({pitch_cm*10:.2f} mm).\n\nDadurch schneiden sich die Gewindegänge selbst weg (0 mm Wandstärke). Fusion 360 kann das nicht zeichnen.\n\nUrsache (wie im Screenshot): Du hast 90° Winkel mit 'Sägegewinde' kombiniert. Bitte wechsle auf 'Trapezgewinde' (welches den Winkel halbiert) oder verringere die Flankenwinkel!")
                    return
                
                # Bodenbreite (Gewindegrund): Die Rille ist hier schmaler
                z_front_bottom = -w_pitch / 2 + y_offset_1 - clearance / 2
                z_rear_bottom = w_pitch / 2 - y_offset_2 + clearance / 2
            
            # --- 2. ZYLINDER-GRENZEN UND ORIENTIERUNG BESTIMMEN ---
            min_z = float('inf')
            max_z = float('-inf')
            
            for edge in face.edges:
                _, p1, p2 = edge.evaluator.getEndPoints()
                for pt in [p1, p2]:
                    v = adsk.core.Vector3D.create(pt.x - raw_origin.x, pt.y - raw_origin.y, pt.z - raw_origin.z)
                    z_val = v.dotProduct(z_axis)
                    min_z = min(min_z, z_val)
                    max_z = max(max_z, z_val)
                    
            p_min = raw_origin.copy()
            v_min = z_axis.copy()
            v_min.scaleBy(min_z)
            p_min.translateBy(v_min)
            
            p_max = raw_origin.copy()
            v_max = z_axis.copy()
            v_max.scaleBy(max_z)
            p_max.translateBy(v_max)
            
            body = face.body
            check_radius = radius - direction_sign * 0.1
            v_rad_scaled = v_rad.copy()
            v_rad_scaled.scaleBy(check_radius)
            
            # Teste min_z Ende (1 mm weiter "draußen")
            p_test_min = p_min.copy()
            v_test_min = z_axis.copy()
            v_test_min.scaleBy(-0.1) 
            p_test_min.translateBy(v_test_min)
            p_test_min.translateBy(v_rad_scaled)
            min_is_open = (body.pointContainment(p_test_min) == adsk.fusion.PointContainment.PointOutsidePointContainment)
            
            # Teste max_z Ende (1 mm weiter "draußen")
            p_test_max = p_max.copy()
            v_test_max = z_axis.copy()
            v_test_max.scaleBy(0.1)
            p_test_max.translateBy(v_test_max)
            p_test_max.translateBy(v_rad_scaled)
            max_is_open = (body.pointContainment(p_test_max) == adsk.fusion.PointContainment.PointOutsidePointContainment)
            
            # Orientierung festlegen: Wir starten am offenen Ende und zeigen ins Material
            if max_is_open and not min_is_open:
                origin = p_max
                z_axis.scaleBy(-1)
            else:
                origin = p_min
                # z_axis bleibt gleich
                
            face_length_cm = max_z - min_z
                
            # X/Y Achsen für lokales Koordinatensystem
            if abs(z_axis.x) < 0.1 and abs(z_axis.y) < 0.1:
                v_temp = adsk.core.Vector3D.create(1, 0, 0)
            else:
                v_temp = adsk.core.Vector3D.create(0, 0, 1)
            
            x_axis = z_axis.crossProduct(v_temp)
            x_axis.normalize()
            y_axis = z_axis.crossProduct(x_axis)
            y_axis.normalize()
            
            transform_matrix = adsk.core.Matrix3D.create()
            transform_matrix.setWithCoordinateSystem(origin, x_axis, y_axis, z_axis)

            # --- 3. AUTOMATISCHER EIN-/AUSLAUF (KOLLISIONSPRÜFUNG) ---
            extra_start = 0.0
            extra_end = 0.0
            auto_io_input = inputs.itemById('auto_io')
            
            if auto_io_input and auto_io_input.value:
                # Wir müssen im LEEREN Raum prüfen (Luft), um einen echten Boden zu finden!
                # Innengewinde (direction_sign = 1): Wir tasten weiter innen (radius - 0.1)
                # Außengewinde (direction_sign = -1): Wir tasten weiter außen (radius + 0.1)
                probe_radius = radius - direction_sign * 0.1
                
                # Check Start (1 mm vor dem Zylinder)
                p_start = adsk.core.Point3D.create(probe_radius, 0, -0.1)
                p_start.transformBy(transform_matrix)
                if body.pointContainment(p_start) == adsk.fusion.PointContainment.PointOutsidePointContainment:
                    extra_start = 1.0
                    
                # Wir tasten die KOMPLETTE Zylinderfläche ab, um den echten Boden zu finden!
                step = 0.05 # 0.5 mm Schritte
                hit_floor = False
                actual_length = face_length_cm
                
                # Wir scannen bis face_length_cm + 0.1 (um sicherzugehen, ob es durchbrochen ist)
                max_probe = face_length_cm + 0.1
                for i in range(1, int(max_probe / step) + 1):
                    z_test = i * step
                    p_test = adsk.core.Point3D.create(probe_radius, 0, z_test)
                    p_test.transformBy(transform_matrix)
                    if body.pointContainment(p_test) != adsk.fusion.PointContainment.PointOutsidePointContainment:
                        hit_floor = True
                        actual_length = z_test - step
                        break
                
                if hit_floor:
                    # Sackloch / Schulter! Wir kappen die Länge auf den verfügbaren Platz.
                    if length_cm > actual_length:
                        length_cm = actual_length
                        
                    # Wie viel Platz bleibt noch für den Auslauf, ohne zu kollidieren?
                    space_left = actual_length - length_cm
                    extra_end = space_left / pitch_cm
                    if extra_end > 1.0:
                        extra_end = 1.0
                else:
                    # Keine Kollision (Durchgangsloch oder frei stehender Bolzen)!
                    # Wir hängen IMMER eine volle Umdrehung Auslauf an, damit das Gewinde
                    # über die GANZ EINGEGEBENE Länge die volle Tiefe behält!
                    extra_end = 1.0

            # Hartes Limit: Gewindelänge darf nie länger sein als der Zylinder selbst
            if length_cm > face_length_cm:
                length_cm = face_length_cm

            turns = length_cm / pitch_cm
            total_turns = turns + extra_start + extra_end
            
            if total_turns <= 0.1:
                ui.messageBox('Fehler: Die berechnete Gewindelänge ist zu kurz (oder das Loch ist zu flach für diese Steigung).')
                return

            z_offset = -extra_start * pitch_cm
            
            # Profil-Z-Werte um Einlauf (z_offset) verschieben
            z_front += z_offset
            z_rear += z_offset
            z_front_bottom += z_offset
            z_rear_bottom += z_offset
            
            # Fade-Distanz und Umdrehungen berechnen (für Profil-Offset am Start)
            fade_dist = depth + 0.2
            fade_turns = min(1.0, total_turns / 2.01)
            start_radius_offset = 0.0
            if auto_io_input and auto_io_input.value:
                start_radius_offset = -direction_sign * fade_dist
            
            # Um Zero-Thickness-Errors in Fusion 360 zu vermeiden, versetzen wir das Profil minimal in Richtung Wand
            y_offset = direction_sign * 0.1
            
            # Wir definieren das Profil im lokalen Koordinatensystem des Zylinders.
            # WICHTIG: Das Profil MUSS exakt am Startpunkt des Pfades gezeichnet werden (inkl. Fade-In Offset!)
            prof_x = radius - y_offset + start_radius_offset
            
            p1_local = adsk.core.Point3D.create(prof_x, 0, z_front)
            p2_local = adsk.core.Point3D.create(prof_x, 0, z_rear)
            
            if thread_type == 'Rundgewinde':
                z_mid = (z_front + z_rear) / 2
                p_mid_local = adsk.core.Point3D.create(prof_x + direction_sign * safe_depth, 0, z_mid)
                p_mid_world = p_mid_local.copy()
            else:
                p3_local = adsk.core.Point3D.create(prof_x + direction_sign * depth, 0, z_rear_bottom)
                p4_local = adsk.core.Point3D.create(prof_x + direction_sign * depth, 0, z_front_bottom)

            # Lokale Punkte in globale Weltkoordinaten transformieren
            p1_world = p1_local.copy()
            p1_world.transformBy(transform_matrix)
            p2_world = p2_local.copy()
            p2_world.transformBy(transform_matrix)
            
            if thread_type == 'Rundgewinde':
                p_mid_world.transformBy(transform_matrix)
            else:
                p3_world = p3_local.copy()
                p3_world.transformBy(transform_matrix)
                p4_world = p4_local.copy()
                p4_world.transformBy(transform_matrix)

            # -------------------------------------------------------------
            # PHASE 3: Helix-Pfad (3D Skizze) und Sweep über BaseFeature
            # -------------------------------------------------------------
            
            # BaseFeature erstellen, um den Verlaufsschutz im Einzelteil zu umgehen
            baseFeatures = rootComp.features.baseFeatures
            baseFeat = baseFeatures.add()
            
            baseFeat.startEdit()
            
            try:
                # 3.2 Ebene erstellen
                planes = rootComp.constructionPlanes
                planeInput = planes.createInput()
                plane_obj = adsk.core.Plane.create(origin, y_axis)
                planeInput.setByPlane(plane_obj)
                custom_plane = planes.add(planeInput)
                
                # 3.3 Profil-Skizze erstellen
                sketches = rootComp.sketches
                profile_sketch = sketches.add(custom_plane)
                profile_sketch.name = "GewindeProfil"
                
                # Weltpunkte in Sketch-Koordinaten transformieren
                pt1 = profile_sketch.modelToSketchSpace(p1_world)
                pt2 = profile_sketch.modelToSketchSpace(p2_world)
                
                # Zeichne Polygon oder Bogen
                lines = profile_sketch.sketchCurves.sketchLines
                l1 = lines.addByTwoPoints(pt1, pt2)
                
                if thread_type == 'Rundgewinde':
                    pt_mid = profile_sketch.modelToSketchSpace(p_mid_world)
                    profile_sketch.sketchCurves.sketchArcs.addByThreePoints(pt2, pt_mid, pt1)
                else:
                    pt3 = profile_sketch.modelToSketchSpace(p3_world)
                    pt4 = profile_sketch.modelToSketchSpace(p4_world)
                    l2 = lines.addByTwoPoints(pt2, pt3)
                    l3 = lines.addByTwoPoints(pt3, pt4)
                    l4 = lines.addByTwoPoints(pt4, pt1)
                
                # 3.4 Helix-Pfad als 3D-Skizze erzeugen
                path_sketch = sketches.add(rootComp.xYConstructionPlane)
                path_sketch.name = "HelixPfad"
                path_sketch.is3D = True
                
                points = adsk.core.ObjectCollection.create()
                
                num_points_per_turn = 36
                total_points = int(total_turns * num_points_per_turn)
                
                # Der Pfad muss exakt zum y_offset des Profils passen!
                base_check_radius = radius - direction_sign * 0.1
                
                for i in range(total_points + 1):
                    t = i / num_points_per_turn
                    angle = t * 2 * math.pi
                    z = z_offset + t * pitch_cm
                    
                    current_radius = base_check_radius
                    
                    # Automatischer radialer Ein-/Auslauf (sanftes Eintauchen/Austauchen)
                    if auto_io_input and auto_io_input.value:
                        if t < fade_turns:
                            # Fade-In (von Luft ins Material) - weicher Cosinus-Übergang
                            u = t / fade_turns
                            fade_factor = (math.cos(u * math.pi) + 1.0) / 2.0
                            current_radius -= direction_sign * fade_dist * fade_factor
                        elif t > total_turns - fade_turns:
                            # Fade-Out (von Material in die Luft) - weicher Cosinus-Übergang
                            u = (t - (total_turns - fade_turns)) / fade_turns
                            fade_factor = (1.0 - math.cos(u * math.pi)) / 2.0
                            current_radius -= direction_sign * fade_dist * fade_factor
                    
                    # Pfad-Helix
                    x = current_radius * math.cos(angle)
                    y = current_radius * math.sin(angle)
                    p = adsk.core.Point3D.create(x, y, z)
                    p.transformBy(transform_matrix)
                    points.add(p)
                    
                spline = path_sketch.sketchCurves.sketchFittedSplines.add(points)
                
            finally:
                # Bearbeitungsmodus beenden, um die Timeline fortzusetzen
                baseFeat.finishEdit()
            
            # 3.5 Sweep Feature (Cut) in der Hauptkomponente ausführen
            sweepFeatures = rootComp.features.sweepFeatures
            path = rootComp.features.createPath(spline)
            
            prof = profile_sketch.profiles.item(0)
            sweepInput = sweepFeatures.createInput(prof, path, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
            
            # Sweep erzeugen (als separater "Fräser"-Körper)
            sweepFeature = sweepFeatures.add(sweepInput)
            tool_body = sweepFeature.bodies.item(0)
            
            # 3.6 Fräser vom Hauptkörper abziehen
            target_comp = body.parentComponent
            combines_target = target_comp.features.combineFeatures
            tools2 = adsk.core.ObjectCollection.create()
            tools2.add(tool_body)
            combineInput2 = combines_target.createInput(body, tools2)
            combineInput2.operation = adsk.fusion.FeatureOperations.CutFeatureOperation
            combines_target.add(combineInput2)
            
            # 3.7 Aufräumen (Skizzen und Hilfsebene ausblenden für saubere Ansicht)
            try:
                profile_sketch.isVisible = False
                path_sketch.isVisible = False
                custom_plane.isVisible = False
            except:
                pass
            
            msg = f'Gewinde erfolgreich erzeugt!\n\nErkannt: {thread_loc_str}\nLänge: {length_cm*10:.2f} mm'
            if extra_start > 0: msg += '\n+ Einlauf oben'
            if extra_end > 0: msg += '\n+ Auslauf unten'
            ui.messageBox(msg)
        except:
            if ui:
                ui.messageBox('Fehler bei der Ausführung:\n{}'.format(traceback.format_exc()))


def run(context):
    try:
        cmdDef = ui.commandDefinitions.itemById(CMD_ID)
        if not cmdDef:
            cmdDef = ui.commandDefinitions.addButtonDefinition(
                CMD_ID, '3D-Druck Gewinde', 'Erzeugt parametrische Gewinde für 3D-Druck')

        onCreated = CustomThreadCommandCreatedHandler()
        cmdDef.commandCreated.add(onCreated)
        handlers.append(onCreated)

        panel = ui.allToolbarPanels.itemById('SolidCreatePanel')
        ctrl = panel.controls.itemById(CMD_ID)
        if not ctrl:
            panel.controls.addCommand(cmdDef)
            
        ui.messageBox('Das Add-In "3D-Druck Gewinde" (Phase 3) wurde erfolgreich geladen!\nEs befindet sich im Menü "Erstellen".')

    except:
        if ui:
            ui.messageBox('Fehler:\n{}'.format(traceback.format_exc()))


def stop(context):
    try:
        panel = ui.allToolbarPanels.itemById('SolidCreatePanel')
        ctrl = panel.controls.itemById(CMD_ID)
        if ctrl:
            ctrl.deleteMe()
            
        cmdDef = ui.commandDefinitions.itemById(CMD_ID)
        if cmdDef:
            cmdDef.deleteMe()
    except:
        if ui:
            ui.messageBox('Fehler beim Stoppen:\n{}'.format(traceback.format_exc()))
